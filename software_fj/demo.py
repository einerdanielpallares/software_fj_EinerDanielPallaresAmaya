"""Simulación de operaciones válidas e inválidas requerida por el ejercicio."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .logger_config import logger
from .manager import GestorSistema


@dataclass(frozen=True)
class ResultadoOperacion:
    numero: int
    nombre: str
    exitosa: bool
    detalle: str


class SimuladorOperaciones:
    """Ejecuta más de diez operaciones sin detenerse ante los errores."""

    def __init__(self) -> None:
        self.gestor = GestorSistema()
        self.resultados: list[ResultadoOperacion] = []

    def _ejecutar(
        self,
        numero: int,
        nombre: str,
        operacion: Callable[[], object],
        debe_fallar: bool = False,
    ) -> object | None:
        try:
            resultado = operacion()
        except Exception as exc:
            logger.exception("Simulación %s produjo una excepción controlada.", numero)
            if debe_fallar:
                detalle = f"Fallo esperado y controlado: {exc}"
                self.resultados.append(
                    ResultadoOperacion(numero, nombre, True, detalle)
                )
            else:
                detalle = f"Fallo no esperado: {exc}"
                self.resultados.append(
                    ResultadoOperacion(numero, nombre, False, detalle)
                )
            return None
        else:
            if debe_fallar:
                detalle = "La operación debía fallar, pero fue aceptada."
                self.resultados.append(
                    ResultadoOperacion(numero, nombre, False, detalle)
                )
            else:
                detalle = f"Operación completada: {resultado}"
                self.resultados.append(
                    ResultadoOperacion(numero, nombre, True, detalle)
                )
            return resultado
        finally:
            logger.debug("Finalizó la simulación de la operación %s.", numero)

    def ejecutar(self) -> list[ResultadoOperacion]:
        self.resultados.clear()

        cliente_1 = self._ejecutar(
            1,
            "Registrar cliente válido",
            lambda: self.gestor.registrar_cliente(
                "10203040", "Ana Torres", "ana@correo.com", "3001234567"
            ),
        )
        cliente_2 = self._ejecutar(
            2,
            "Registrar segundo cliente válido",
            lambda: self.gestor.registrar_cliente(
                "99887766", "Carlos Ruiz", "carlos@correo.com", "+573104567890"
            ),
        )
        self._ejecutar(
            3,
            "Rechazar cliente con correo inválido",
            lambda: self.gestor.registrar_cliente(
                "55667788", "Laura Méndez", "correo-invalido", "3007654321"
            ),
            debe_fallar=True,
        )
        self._ejecutar(
            4,
            "Rechazar documento duplicado",
            lambda: self.gestor.registrar_cliente(
                "10203040", "Otra Persona", "otra@correo.com", "3000000000"
            ),
            debe_fallar=True,
        )

        sala = self._ejecutar(
            5,
            "Crear reserva de sala válida",
            lambda: self.gestor.crear_sala(
                "Sala Ejecutiva", 80_000, 12, "Piso 3", True
            ),
        )
        self._ejecutar(
            6,
            "Rechazar sala con capacidad inválida",
            lambda: self.gestor.crear_sala(
                "Sala Imposible", 50_000, 0, "Piso 1", False
            ),
            debe_fallar=True,
        )
        equipo = self._ejecutar(
            7,
            "Crear alquiler de equipo válido",
            lambda: self.gestor.crear_equipo(
                "Portátil Desarrollo", 120_000, "Computador portátil", "LT-001", 250_000
            ),
        )
        asesoria = self._ejecutar(
            8,
            "Crear asesoría válida",
            lambda: self.gestor.crear_asesoria(
                "Arquitectura de Software",
                150_000,
                "Arquitectura empresarial",
                "Ing. Sofía Pérez",
                "Virtual",
            ),
        )
        self._ejecutar(
            9,
            "Rechazar asesoría con modalidad incorrecta",
            lambda: self.gestor.crear_asesoria(
                "Asesoría Inválida",
                100_000,
                "Pruebas",
                "Consultor X",
                "Telepatía",
            ),
            debe_fallar=True,
        )

        reserva_1 = None
        if cliente_1 is not None and sala is not None:
            reserva_1 = self._ejecutar(
                10,
                "Crear reserva válida",
                lambda: self.gestor.crear_reserva(cliente_1, sala, 3),
            )
        else:
            self.resultados.append(
                ResultadoOperacion(10, "Crear reserva válida", False, "Faltan datos previos.")
            )

        if reserva_1 is not None:
            self._ejecutar(
                11,
                "Confirmar reserva",
                lambda: (reserva_1.confirmar() or reserva_1),
            )
            self._ejecutar(
                12,
                "Procesar reserva con impuesto y descuento",
                lambda: reserva_1.procesar(impuesto=19, descuento=10),
            )
            self._ejecutar(
                13,
                "Rechazar cancelación de reserva procesada",
                lambda: reserva_1.cancelar("Cambio de decisión"),
                debe_fallar=True,
            )

        if cliente_2 is not None and equipo is not None:
            self._ejecutar(
                14,
                "Rechazar reserva con duración negativa",
                lambda: self.gestor.crear_reserva(cliente_2, equipo, -2),
                debe_fallar=True,
            )

        if cliente_2 is not None and asesoria is not None:
            reserva_2 = self._ejecutar(
                15,
                "Crear segunda reserva válida",
                lambda: self.gestor.crear_reserva(cliente_2, asesoria, 2.5),
            )
            if reserva_2 is not None:
                self._ejecutar(
                    16,
                    "Cancelar reserva pendiente",
                    lambda: (reserva_2.cancelar("Cliente no puede asistir") or reserva_2),
                )

        # Encadenamiento explícito: el error de descuento nace dentro del
        # cálculo y se transforma en ServicioInvalidoError usando "raise ... from".
        if asesoria is not None:
            self._ejecutar(
                17,
                "Rechazar descuento superior al 100 %",
                lambda: asesoria.calcular_costo(2, 19, 150),
                debe_fallar=True,
            )

        logger.info(
            "Simulación finalizada: %s operaciones, %s correctas.",
            len(self.resultados),
            sum(r.exitosa for r in self.resultados),
        )
        return list(self.resultados)


def ejecutar_demo_consola() -> int:
    simulador = SimuladorOperaciones()
    resultados = simulador.ejecutar()

    print("\nSIMULACIÓN DEL SISTEMA SOFTWARE FJ")
    print("=" * 90)
    for resultado in resultados:
        marca = "OK" if resultado.exitosa else "ERROR"
        print(
            f"{resultado.numero:02d}. [{marca:^5}] "
            f"{resultado.nombre}: {resultado.detalle}"
        )
    print("=" * 90)
    correctas = sum(r.exitosa for r in resultados)
    print(f"Resultado: {correctas}/{len(resultados)} operaciones controladas correctamente.")
    return 0 if correctas == len(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(ejecutar_demo_consola())
