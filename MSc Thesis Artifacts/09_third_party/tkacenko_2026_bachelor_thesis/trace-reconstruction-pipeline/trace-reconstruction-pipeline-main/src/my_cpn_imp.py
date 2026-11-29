import copy
from collections import Counter
from typing import Optional, Union, Callable, Dict, Any, List, Tuple
from cpnpy.cpn.cpn_imp import Transition as OriginalTransition
from cpnpy.cpn.cpn_imp import EvaluationContext as OriginalEvaluationContext
from cpnpy.cpn.cpn_imp import CPN as OriginalCPN


class Transition(OriginalTransition):
    """
    Extended Transition class supporting string expressions
    as well as callable lambda functions for guards.
    """

    def __init__(
            self,
            name: str,
            guard: Optional[Union[str, Callable]] = None,
            variables: Optional[List[str]] = None,
            transition_delay: int = 0,
            **kwargs
    ):
        super().__init__(
            name=name,
            guard=guard,
            variables=variables,
            transition_delay=transition_delay,
            **kwargs
        )
        self.guard_expr = guard


class EvaluationContext(OriginalEvaluationContext):
    """
    Extended EvaluationContext handling both guard and arc evaluations,
    optimizing arcs by caching compiled bytecodes and allowing lambda expressions.
    """

    def evaluate_guard(self, guard_expr: Optional[Union[str, Callable]], binding: Dict[str, Any]) -> bool:
        # 1. No guard defined -> transition is allowed to fire
        if not guard_expr:
            return True

        # 2. Guard is a callable (e.g., lambda function)
        if callable(guard_expr):
            try:
                # Execute function directly passing the binding dictionary
                return bool(guard_expr(binding))
            except Exception:
                # Silently catch errors caused by partial bindings during search trees
                return False

        # 3. Fallback: Guard is a string expression
        return bool(eval(guard_expr, getattr(self, 'env', {}), binding))

    def evaluate_arc(self, arc_expr: Any, binding: Dict[str, Any]) -> Tuple[List[Any], int]:
        delay = 0
        val = None

        # ==========================================
        # CASE 1: Callable (Lambdas)
        # ==========================================
        if callable(arc_expr):
            val = arc_expr(binding)
            # Support lambdas returning both value and delay as a tuple
            if isinstance(val, tuple) and len(val) == 2:
                val, delay = val

        # ==========================================
        # CASE 2: Strings (Optimized with caching)
        # ==========================================
        elif isinstance(arc_expr, str):
            if not hasattr(self, '_arc_cache'):
                self._arc_cache = {}

            if arc_expr not in self._arc_cache:
                if "@+" in arc_expr:
                    parts = arc_expr.split('@+')
                    expr_code = compile(parts[0].strip(), '<string>', 'eval')
                    delay_code = compile(parts[1].strip(), '<string>', 'eval')
                    self._arc_cache[arc_expr] = (expr_code, delay_code)
                else:
                    expr_code = compile(arc_expr, '<string>', 'eval')
                    self._arc_cache[arc_expr] = (expr_code, None)

            expr_code, delay_code = self._arc_cache[arc_expr]

            val = eval(expr_code, getattr(self, 'env', {}), binding)
            if delay_code is not None:
                delay = eval(delay_code, getattr(self, 'env', {}), binding)

        # ==========================================
        # CASE 3: Unknown format (Error Handling)
        # ==========================================
        else:
            print(f"WARNING: Fallback evaluation triggered. Unsupported format.")
            val = eval(arc_expr, getattr(self, 'env', {}), binding)
            raise ValueError(f"Unsupported arc_expr format: {type(arc_expr)}")

        if isinstance(val, list):
            return val, delay
        return [val], delay


class CPN(OriginalCPN):
    """
    Extended CPN engine that implements 'Early Pruning' using
    callable guard expressions to drastically speed up token binding
    in complex search trees.
    """

    def _backtrack_binding(
            self,
            variables: List[str],
            token_pool: List[Any],
            context: Any,
            t: Any,
            marking: Any,
            partial_binding: Dict[str, Any],
            used_indices: set
    ) -> Optional[Dict[str, Any]]:

        # ==========================================
        # EARLY PRUNING
        # ==========================================
        if getattr(t, 'guard_expr', None) and callable(t.guard_expr):
            try:
                # If the guard evaluates to False already, prune this entire branch.
                if not t.guard_expr(partial_binding):
                    return None
            except Exception:
                pass

        # ==========================================
        # DELEGATE TO ORIGINAL LOGIC
        # ==========================================
        return super()._backtrack_binding(
            variables,
            token_pool,
            context,
            t,
            marking,
            partial_binding,
            used_indices
        )