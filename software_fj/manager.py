"""Capa de aplicación: gestión de listas internas y reglas de negocio."""

from __future__ import annotations

from functools import singledispatchmethod
from typing import Any

from .exceptions import (
    ClienteInvalidoError,
    RecursoDuplicadoError,
    RecursoNoEncontradoError,
    ReservaError,
    ServicioInvalidoError,
    SistemaFJError,
    ValidacionError,
)
from .logger_config import logger
from .models import (
    AlquilerEquipo,
    AsesoriaEspecializada,
    Cliente,
    Entidad,
    Reserva,
    ReservaSala,
    Servicio,
)


class GestorSistema:
    """Fachada del sistema; administra objetos en memoria, sin base de datos."""

    def __init__(self) -> None:
        self._clientes: list[Cliente] = []
        self._servicios: list[Servicio] = []
        self._reservas: list[Reserva] = []
        logger.info("GestorSistema inicializado.")

    @property
    def clientes(self) -> tuple[Cliente, ...]:
        """Expone una vista inmutable de los clientes."""
        return tuple(self._clientes)

    @property
    def servicios(self) -> tuple[Servicio, ...]:
        """Expone una vista inmutable de los servicios."""
        return tuple(self._servicios)

    @property
    def reservas(self) -> tuple[Reserva, ...]:
        """Expone una vista inmutable de las reservas."""
        return tuple(self._reservas)

    def registrar_cliente(
        self, documento: str, nombre: str, email: str, telefono: str
    ) -> Cliente:
        """Registra un cliente, rechazando documento y correo duplicados."""
        try:
            documento_normalizado = str(documento).strip().upper()
            email_normalizado = str(email).strip().lower()

            if any(c.documento == documento_normalizado for c in self._clientes):
                raise RecursoDuplicadoError(
                    f"Ya existe un cliente con documento {documento_normalizado}."
                )
            if any(c.email == email_normalizado for c in self._clientes):
                raise RecursoDuplicadoError(
                    f"Ya existe un cliente con correo {email_normalizado}."
                )

            cliente = Cliente(documento, nombre, email, telefono)
        except RecursoDuplicadoError:
            logger.exception("Registro duplicado de cliente.")
            raise
        except (SistemaFJError, TypeError, ValueError) as exc:
            logger.exception("Error controlado al registrar cliente.")
            raise ClienteInvalidoError(
                f"No fue posible registrar el cliente: {exc}"
            ) from exc
        except Exception as exc:
            logger.exception("Error inesperado al registrar cliente.")
            raise ClienteInvalidoError(
                "Ocurrió un error inesperado al registrar el cliente."
            ) from exc
        else:
            self._clientes.append(cliente)
            logger.info("Cliente agregado a la lista interna: id=%s", cliente.id)
            return cliente
        finally:
            logger.debug("Finalizó el intento de registrar un cliente.")

    def registrar_servicio(self, servicio: Servicio) -> Servicio:
        try:
            if not isinstance(servicio, Servicio):
                raise ServicioInvalidoError(
                    "El objeto recibido no es una instancia de Servicio."
                )
            if any(
                s.nombre.casefold() == servicio.nombre.casefold()
                for s in self._servicios
            ):
                raise RecursoDuplicadoError(
                    f"Ya existe un servicio llamado '{servicio.nombre}'."
                )
            if isinstance(servicio, AlquilerEquipo) and any(
                isinstance(s, AlquilerEquipo) and s.serial == servicio.serial
                for s in self._servicios
            ):
                raise RecursoDuplicadoError(
                    f"Ya existe un equipo con serial {servicio.serial}."
                )
        except (ServicioInvalidoError, RecursoDuplicadoError):
            logger.exception("No fue posible registrar el servicio.")
            raise
        else:
            self._servicios.append(servicio)
            logger.info("Servicio agregado a la lista interna: id=%s", servicio.id)
            return servicio
        finally:
            logger.debug("Finalizó el intento de registrar un servicio.")

    def crear_sala(
        self,
        nombre: str,
        tarifa_base: float,
        capacidad: int,
        ubicacion: str,
        tiene_proyector: bool = False,
    ) -> ReservaSala:
        try:
            servicio = ReservaSala(
                nombre, tarifa_base, capacidad, ubicacion, tiene_proyector
            )
            return self.registrar_servicio(servicio)
        except SistemaFJError:
            raise
        except Exception as exc:
            logger.exception("Error inesperado al crear una sala.")
            raise ServicioInvalidoError(
                "No fue posible crear el servicio de sala."
            ) from exc

    def crear_equipo(
        self,
        nombre: str,
        tarifa_base: float,
        tipo_equipo: str,
        serial: str,
        deposito: float = 0.0,
    ) -> AlquilerEquipo:
        try:
            servicio = AlquilerEquipo(
                nombre, tarifa_base, tipo_equipo, serial, deposito
            )
            return self.registrar_servicio(servicio)
        except SistemaFJError:
            raise
        except Exception as exc:
            logger.exception("Error inesperado al crear un equipo.")
            raise ServicioInvalidoError(
                "No fue posible crear el servicio de equipo."
            ) from exc

    def crear_asesoria(
        self,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        consultor: str,
        modalidad: str,
    ) -> AsesoriaEspecializada:
        try:
            servicio = AsesoriaEspecializada(
                nombre, tarifa_base, especialidad, consultor, modalidad
            )
            return self.registrar_servicio(servicio)
        except SistemaFJError:
            raise
        except Exception as exc:
            logger.exception("Error inesperado al crear una asesoría.")
            raise ServicioInvalidoError(
                "No fue posible crear el servicio de asesoría."
            ) from exc

    def crear_reserva(
        self, cliente: Cliente, servicio: Servicio, duracion: float
    ) -> Reserva:
        try:
            if cliente not in self._clientes:
                raise RecursoNoEncontradoError(
                    "El cliente no está registrado en el sistema."
                )
            if servicio not in self._servicios:
                raise RecursoNoEncontradoError(
                    "El servicio no está registrado en el sistema."
                )
            if not servicio.disponible:
                raise ReservaError(
                    f"El servicio '{servicio.nombre}' no está disponible."
                )
            reserva = Reserva(cliente, servicio, duracion)
        except SistemaFJError:
            logger.exception("No fue posible crear la reserva.")
            raise
        except Exception as exc:
            logger.exception("Error inesperado al crear reserva.")
            raise ReservaError("Error inesperado al crear la reserva.") from exc
        else:
            self._reservas.append(reserva)
            logger.info("Reserva agregada a la lista interna: id=%s", reserva.id)
            return reserva
        finally:
            logger.debug("Finalizó el intento de crear una reserva.")

    def obtener_cliente(self, cliente_id: int) -> Cliente:
        for cliente in self._clientes:
            if cliente.id == cliente_id:
                return cliente
        raise RecursoNoEncontradoError(f"No existe el cliente con id {cliente_id}.")

    def obtener_servicio(self, servicio_id: int) -> Servicio:
        for servicio in self._servicios:
            if servicio.id == servicio_id:
                return servicio
        raise RecursoNoEncontradoError(
            f"No existe el servicio con id {servicio_id}."
        )

    def obtener_reserva(self, reserva_id: int) -> Reserva:
        for reserva in self._reservas:
            if reserva.id == reserva_id:
                return reserva
        raise RecursoNoEncontradoError(f"No existe la reserva con id {reserva_id}.")

    @singledispatchmethod
    def buscar(self, criterio: Any) -> list[Entidad]:
        """
        Sobrecarga dinámica real:
        - int: busca por identificador.
        - str: busca coincidencias textuales.
        """
        raise ValidacionError(
            f"No existe una variante de búsqueda para {type(criterio).__name__}."
        )

    @buscar.register
    def _(self, criterio: int) -> list[Entidad]:
        recursos: list[Entidad] = [
            *self._clientes,
            *self._servicios,
            *self._reservas,
        ]
        return [recurso for recurso in recursos if recurso.id == criterio]

    @buscar.register
    def _(self, criterio: str) -> list[Entidad]:
        texto = criterio.strip().casefold()
        if not texto:
            raise ValidacionError("El texto de búsqueda no puede estar vacío.")

        encontrados: list[Entidad] = []
        for cliente in self._clientes:
            if texto in str(cliente).casefold() or texto in cliente.email.casefold():
                encontrados.append(cliente)
        for servicio in self._servicios:
            if (
                texto in str(servicio).casefold()
                or texto in servicio.describir().casefold()
            ):
                encontrados.append(servicio)
        for reserva in self._reservas:
            if texto in str(reserva).casefold():
                encontrados.append(reserva)
        return encontrados

    def resumen(self) -> dict[str, int]:
        return {
            "clientes": len(self._clientes),
            "servicios": len(self._servicios),
            "servicios_disponibles": sum(s.disponible for s in self._servicios),
            "reservas": len(self._reservas),
            "reservas_pendientes": sum(
                r.estado.value == "Pendiente" for r in self._reservas
            ),
            "reservas_confirmadas": sum(
                r.estado.value == "Confirmada" for r in self._reservas
            ),
            "reservas_procesadas": sum(
                r.estado.value == "Procesada" for r in self._reservas
            ),
            "reservas_canceladas": sum(
                r.estado.value == "Cancelada" for r in self._reservas
            ),
        }
