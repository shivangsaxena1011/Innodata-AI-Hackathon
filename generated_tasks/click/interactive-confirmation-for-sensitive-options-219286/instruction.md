# Interactive confirmation for sensitive options

Introduce a new 'confirm_on_set' attribute to the Option class that triggers a terminal confirmation prompt when the option is provided, preventing accidental execution of destructive commands.

## Background
Users often perform destructive operations, like '--delete-all', which can be dangerous if triggered accidentally. Currently, developers must manually implement prompts inside command callbacks. By adding a declarative 'confirm_on_set' option, Click can handle this natively, improving safety and reducing boilerplate.

## Requirements
1. Modify 'click.Option.__init__' to accept a 'confirm_on_set' boolean parameter (default False).
2. If 'confirm_on_set' is True, intercept the option during parsing/processing.
3. Implement a confirmation prompt using the existing 'click.termui.confirm' helper.
4. The prompt message should be customizable or default to something like 'Are you sure you want to use [option]?'.
5. If the user answers 'no' or aborts, the command must stop execution immediately, similar to how 'abort' works in Click.
6. Ensure 'confirm_on_set' works seamlessly with both flag options (boolean) and value-taking options.
7. The confirmation must only occur when the option is actually provided by the user (i.e., not when the default value is used).

## Acceptance criteria
- **AC1**: Providing an option defined with 'confirm_on_set=True' on the CLI triggers a 'y/n' confirmation prompt before the command executes.
- **AC2**: Answering 'n' (or 'no') to the confirmation prompt causes the command to abort and output nothing else.
- **AC3**: Answering 'y' (or 'yes') to the confirmation prompt allows the command to proceed normally.
- **AC4**: If the option with 'confirm_on_set=True' is NOT provided on the command line, no prompt appears.
- **AC5**: The prompt logic correctly handles non-interactive environments by defaulting to Abort if input is not available, or potentially configurable via standard Click patterns.
- **AC6**: Confirmation prompt works correctly regardless of whether the option is a flag ('is_flag=True') or takes a value.

## Interface contract
Implement exactly these public names; automated checks use them.

- `click.core` → **method** `def __init__(self, ..., confirm_on_set: bool = False, ...)`  
  Initializes the option with a new confirm_on_set attribute.
- `click.core` → **method** `def handle_parse_result(self, ctx: Context, opts: Mapping[str, Any], args: list[str]) -> tuple[Any, list[str]]`  
  Extended to check for confirm_on_set status. If active and the option is present in opts, it will call click.termui.confirm to solicit user input before finalizing the parse result.

## Edge cases
- The command is run in a non-interactive environment (e.g., piped input or CI).
- The option is provided multiple times (should we prompt for each? or only once?).
- The option is used with a default value (should not prompt).

## Error handling
- Abort the command if confirmation is denied.
- Handle EOFError/KeyboardInterrupt during the prompt by aborting.

## Interaction with existing behaviour
- The feature hooks into Option.handle_parse_result, which is the standard place where parameter values are processed after parsing.

## Constraints
- Do not add any new third-party dependencies.
- Ensure full backward compatibility with existing option definitions.
- Do not modify existing tests; add new tests in a separate file if needed.
- Do not modify or delete existing tests.
- Do not add new third-party dependencies.
- Keep all existing behaviour working.

## Out of scope
- Customizing the confirmation prompt text beyond simple defaults (this is a V2 improvement).
- Integration with shell completion.

## Environment
The repository (python) is in the current working directory. You may run the existing test suite to check your work.
