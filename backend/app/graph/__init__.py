"""Agent orchestration graph.

Note: `workflow` is intentionally NOT imported here. It imports the `agents`
package, which in turn imports `graph.state`; importing workflow eagerly would
create a circular import. Import it directly from `app.graph.workflow`.
"""
from .state import GraphState  # noqa: F401
