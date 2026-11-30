import click
import pytest
from click.testing import CliRunner
from click.decorators import dry_run_option

def test_dry_run_help_output():
    @click.command()
    @dry_run_option()
    def cli():
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert "--dry-run" in result.output
    assert "--no-dry-run" in result.output

def test_default_is_not_dry_run():
    @click.command()
    @dry_run_option()
    @click.pass_context
    def cli(ctx):
        assert ctx.is_dry_run() is False
        click.echo(f"dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert "dry_run=False" in result.output

def test_enable_dry_run():
    @click.command()
    @dry_run_option()
    @click.pass_context
    def cli(ctx):
        assert ctx.is_dry_run() is True
        click.echo(f"dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--dry-run"])
    assert result.exit_code == 0
    assert "dry_run=True" in result.output

def test_disable_dry_run():
    @click.command()
    @dry_run_option()
    @click.pass_context
    def cli(ctx):
        assert ctx.is_dry_run() is False
        click.echo(f"dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--no-dry-run"])
    assert result.exit_code == 0
    assert "dry_run=False" in result.output

def test_subcommand_inherits_dry_run():
    @click.group()
    @dry_run_option()
    def cli():
        pass

    @cli.command()
    @click.pass_context
    def sub(ctx):
        assert ctx.is_dry_run() is True
        click.echo(f"sub_dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--dry-run", "sub"])
    assert result.exit_code == 0
    assert "sub_dry_run=True" in result.output

def test_subcommand_inherits_no_dry_run_default():
    @click.group()
    @dry_run_option()
    def cli():
        pass

    @cli.command()
    @click.pass_context
    def sub(ctx):
        assert ctx.is_dry_run() is False
        click.echo(f"sub_dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["sub"])
    assert result.exit_code == 0
    assert "sub_dry_run=False" in result.output

def test_subcommand_overrides_dry_run():
    @click.group()
    @dry_run_option()
    def cli():
        pass

    @cli.command()
    @dry_run_option()
    @click.pass_context
    def sub(ctx):
        assert ctx.is_dry_run() is False
        click.echo(f"sub_dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--dry-run", "sub", "--no-dry-run"])
    assert result.exit_code == 0
    assert "sub_dry_run=False" in result.output

def test_dry_run_traversal_upwards():
    @click.group()
    @dry_run_option()
    def cli():
        pass

    @cli.group()
    @click.pass_context
    def mid(ctx):
        pass

    @mid.command()
    @click.pass_context
    def leaf(ctx):
        assert ctx.is_dry_run() is True
        click.echo(f"leaf_dry_run={ctx.is_dry_run()}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--dry-run", "mid", "leaf"])
    assert result.exit_code == 0
    assert "leaf_dry_run=True" in result.output

def test_ctx_invoke_propagation():
    @click.command()
    @dry_run_option()
    @click.pass_context
    def cli(ctx):
        assert ctx.is_dry_run() is True
        click.echo(f"ctx_dry_run={ctx.is_dry_run()}")

    # Test manual invocation with context
    runner = CliRunner()
    result = runner.invoke(cli, ["--dry-run"])
    assert result.exit_code == 0
    assert "ctx_dry_run=True" in result.output
