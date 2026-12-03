"""CLI de inferencia (TU). Uso: uv run predecir --input ejemplos/reserva.json"""
import argparse
import json
import sys
from pathlib import Path
from reservas.inference import predecir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Riesgo de cancelacion de una reserva")
    parser.add_argument("--input", required=True, help="Fichero JSON con la reserva")
    args = parser.parse_args(argv)

    # TODO: lee el JSON de args.input, llama a predecir() e imprime el
    #   resultado con json.dumps. Devuelve 0 si todo va bien.
    #   Si el fichero no existe (OSError), el JSON esta roto
    #   (json.JSONDecodeError) o los campos son incorrectos (ValueError),
    #   escribe "Error: ..." en sys.stderr y devuelve 1. Un CLI no debe
    #   terminar con una traza de Python.
    #   Comprobacion: tests/test_cli.py
    if not Path(args.input).exists():
        print(f"El archivo de entrada no existe: {args.input}", file=sys.stderr)
        return 1
    with open(args.input, "r") as file:
        try:
            data = json.load(file)
            result = json.dumps(predecir(data))
            print(result)
            return 0
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        except json.JSONDecodeError:
            print(f"Error en el JSON", file=sys.stderr)
            return 1



if __name__ == "__main__":
    sys.exit(main())
