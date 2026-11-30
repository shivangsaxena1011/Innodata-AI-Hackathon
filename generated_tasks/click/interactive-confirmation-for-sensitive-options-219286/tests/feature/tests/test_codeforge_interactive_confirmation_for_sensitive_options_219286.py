import pytest
import click
from click.testing import CliRunner

def test_option_init_accepts_confirm_on_set():
    """Requirement: Modify 'click.Option.__init__' to accept a 'confirm_on_set' boolean parameter."""
    opt = click.Option(["--delete"], confirm_on_set=True)
    assert opt.confirm_on_set is True

    opt_default = click.Option(["--keep"])
    assert opt_default.confirm_on_set is False

def test_confirm_on_set_triggers_prompt_and_proceeds_on_yes():
    """AC1, AC3: Providing option with confirm_on_set=True triggers confirmation and proceeds on 'y'."""
    runner = CliRunner()

    @click.command()
    @click.option("--delete", is_flag=True, confirm_on_set=True)
    def cli(delete):
        click.echo("Deleted!")

    result = runner.invoke(cli, ["--delete"], input="y\n")
    assert result.exit_code == 0
    assert "Deleted!" in result.output
    assert "Are you sure" in result.output

def test_confirm_on_set_aborts_on_no():
    """AC2, AC5: Answering 'n' causes the command to abort. Must not run command logic."""
    runner = CliRunner()

    @click.command()
    @click.option("--delete", is_flag=True, confirm_on_set=True)
    def cli(delete):
        click.echo("Deleted!")

    result = runner.invoke(cli, ["--delete"], input="n\n")
    # Requirement: Command must stop execution immediately. 
    # The previous mutant failed this by just returning from the handler without calling abort.
    assert result.exit_code != 0
    assert "Deleted!" not in result.output

def test_confirm_on_set_not_triggered_if_option_absent():
    """AC4: No prompt if option not provided."""
    runner = CliRunner()

    @click.command()
    @click.option("--delete", is_flag=True, confirm_on_set=True)
    def cli(delete):
        click.echo("Normal execution")

    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "Normal execution" in result.output
    assert "Are you sure" not in result.output

def test_confirm_on_set_not_triggered_on_default():
    """AC4: No prompt if option not provided (uses default value)."""
    runner = CliRunner()

    @click.command()
    @click.option("--count", default=1, confirm_on_set=True)
    def cli(count):
        click.echo(f"Count: {count}")

    # Should not prompt, even though count has a default value (default is not 'provided')
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "Count: 1" in result.output
    assert "Are you sure" not in result.output

def test_confirm_on_set_works_with_value_options():
    """AC6: Confirmation works for non-flag options."""
    runner = CliRunner()

    @click.command()
    @click.option("--name", confirm_on_set=True)
    def cli(name):
        click.echo(f"Name: {name}")

    result = runner.invoke(cli, ["--name", "Alice"], input="y\n")
    assert result.exit_code == 0
    assert "Name: Alice" in result.output
    assert "Are you sure" in result.output

def test_confirm_on_set_handles_eof_as_abort():
    """AC5: Handle EOFError/KeyboardInterrupt during the prompt by aborting."""
    runner = CliRunner()

    @click.command()
    @click.option("--delete", is_flag=True, confirm_on_set=True)
    def cli(delete):
        click.echo("Deleted!")

    # Empty input (EOF) should trigger abort
    result = runner.invoke(cli, ["--delete"], input="")
    assert result.exit_code != 0
    assert "Deleted!" not in result.output

def test_confirm_on_set_uses_termui_confirm():
    """AC5: Ensure it uses click.termui.confirm, not just custom input() which fails non-interactive tests."""
    # A simple way to check if it uses termui.confirm is to check if it respects "y/n" standard formats
    # if it were using raw input(), it might not handle 'yes' or 'no' correctly if hardcoded logic is wrong.
    runner = CliRunner()

    @click.command()
    @click.option("--delete", is_flag=True, confirm_on_set=True)
    def cli(delete):
        click.echo("Deleted!")

    result = runner.invoke(cli, ["--delete"], input="yes\n")
    assert result.exit_code == 0
    assert "Deleted!" in result.output
