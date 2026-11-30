# Enable dry-run state tracking for commands

Introduce a standardized '--dry-run' command line option mechanism that automatically manages execution state across command hierarchies.

## Background
Developers currently implement '--dry-run' flags manually, leading to inconsistent implementations and fragmented state management. This feature provides a built-in mechanism that allows commands to easily support dry-run modes, with states that automatically propagate through nested subcommands for consistent behavior in complex CLI applications.

## Requirements
1. Add 'dry_run' parameter to the Context constructor, defaulting to False.
2. The Context class must maintain the 'dry_run' state.
3. Implement the 'dry_run_option' decorator that adds '--dry-run' and '--no-dry-run' flags to a command.
4. The 'dry_run_option' must configure the context state so that executing the command with '--dry-run' sets 'ctx.dry_run' to True, and '--no-dry-run' sets it to False.
5. Sub-commands must inherit the 'dry_run' state from their parent context unless explicitly overridden by an option at the sub-command level.
6. Ensure 'Context.is_dry_run()' correctly reports the effective dry-run status, traversing up the parent context chain if necessary.

## Acceptance criteria
- **AC1**: The @click.dry_run_option decorator adds --dry-run and --no-dry-run options to the decorated command's help output.
- **AC2**: Invoking a command with --dry-run results in ctx.is_dry_run() returning True within the command's execution context.
- **AC3**: Invoking a command with --no-dry-run results in ctx.is_dry_run() returning False within the command's execution context.
- **AC4**: A sub-command, when invoked under a parent command with --dry-run, correctly inherits the True state if not explicitly disabled.
- **AC5**: ctx.is_dry_run() returns False by default when no option has been provided.

## Interface contract
Implement exactly these public names; automated checks use them.

- `click.core` → **method** `def is_dry_run(self) -> bool`  
  Returns True if the current context or any of its parent contexts have explicitly set dry_run to True. Returns False otherwise.
- `click.decorators` → **function** `def dry_run_option(**attrs: t.Any) -> t.Callable[[t.Callable[..., t.Any]], t.Callable[..., t.Any]]`  
  Decorator that adds '--dry-run/--no-dry-run' flags to a command. The callback for these flags updates the associated context's dry_run state.

## Edge cases
- Overriding a parent's True dry-run state with --no-dry-run in a sub-command.
- Dry-run state persistence when invoking commands through 'ctx.invoke' or 'ctx.forward'.
- Conflicting definitions of dry-run state in deeply nested command hierarchies.

## Error handling
- No specific new error types required; standard Argument/Option parsing errors apply.

## Interaction with existing behaviour
- Interacts with Context inheritance mechanism; dry_run state must be passed down from parent to child contexts during command resolution.

## Constraints
- Do not add any new third-party dependencies.
- Maintain full backward compatibility with existing command definitions.
- Do not modify existing tests; implement new tests to verify this functionality.
- Do not modify or delete existing tests.
- Do not add new third-party dependencies.
- Keep all existing behaviour working.

## Out of scope
- Persistence of dry-run state to configuration files.
- Automatic application of dry-run mode to specific I/O operations (this remains the user's responsibility).

## Environment
The repository (python) is in the current working directory. You may run the existing test suite to check your work.
