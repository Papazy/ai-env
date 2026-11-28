# Task handoff

Create a local task record from tasks/handoff-template.json. Fill objective, constraints, current state, workspace, relevant evidence, failed approaches, acceptance criteria and verification records. Preserve exact acceptance criteria across the handoff.

State what is observed, inferred and unknown. Include remaining work, relevant tool/access dependencies, authorization boundaries, source/commit identity when known and the last useful reproduction. Mark sensitive records restricted and keep them with the relevant project scope.

Before handing off, check completeness with python3 ~/ai-env/bin/context.py --validate-handoff <file>. This validates the record's shape and required evidence fields. The receiving agent still needs to read and assess it.

Choose a task record explicitly. The bootstrap never loads a task archive automatically. Use the existing Orca handoff procedure when the owner requests an Orca transfer. Sending context to another agent or external service requires the task's authorization and privacy scope.
