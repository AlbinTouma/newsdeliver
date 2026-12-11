from newsdeliver.cli import app
import typer

if __name__ == "__main__":
    try:
        app()
    except Exception as e:
        typer.secho("Unexpected error")