"""Modelos de dominio orientados a objetos del Sistema Software FJ."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
import math
import re
from typing import Any, ClassVar, overload

from .exceptions import (
    ClienteInvalidoError,
    DuracionInvalidaError,
    EstadoReservaError,
    ServicioInvalidoError,
    ServicioNoDisponibleError,
    ValidacionError,
)
from .logger_config import logger


def _texto_obligatorio(valor: Any, campo: str, minimo: int = 2, maximo: int = 100) -> str:
    """Valida y normaliza una cadena obligatoria."""
    if valor is None:
        raise ValidacionError(f"El campo '{campo}' es obligatorio.")
    texto = str(valor).strip()
    if not (minimo <= len(texto) <= maximo):
        raise ValidacionError(
            f"El campo '{campo}' debe tener entre {minimo} y {maximo} caracteres."
        )
    return texto


def _numero_positivo(valor: Any, campo: str, permitir_cero: bool = False) -> float:
    """Convierte y valida un valor numérico finito."""
    try:
        numero = float(valor)
    except (TypeError, ValueError) as exc:
        raise ValidacionError(f"El campo '{campo}' debe ser numérico.") from exc

    if not math.isfinite(numero):
        raise ValidacionError(f"El campo '{campo}' debe ser un número finito.")

    limite_invalido = numero < 0 if permitir_cero else numero <= 0
    if limite_invalido:
        operador = "mayor o igual que cero" if permitir_cero else "mayor que cero"
        raise ValidacionError(f"El campo '{campo}' debe ser {operador}.")
    return numero


class Entidad(ABC):
    """Clase abstracta general para las entidades identificables del sistema."""

    _contador: ClassVar[int] = 0

    def __init__(self) -> None:
        Entidad._contador += 1
        self._id = Entidad._contador
        self._creado_en = datetime.now()

    @property
    def id(self) -> int:
        return self._id

    @property
    def creado_en(self) -> datetime:
        return self._creado_en

    @abstractmethod
    def validar(self) -> None:
        """Verifica que la entidad mantenga un estado válido."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Devuelve una representación serializable de la entidad."""


class Cliente(Entidad):
    """Cliente con datos personales encapsulados y validación estricta."""

    EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    TELEFONO_RE = re.compile(r"^\+?\d{7,15}$")
    DOCUMENTO_RE = re.compile(r"^[A-Za-z0-9-]{5,20}$")

    def __init__(self, documento: str, nombre: str, email: str, telefono: str) -> None:
        super().__init__()
        self.__documento = ""
        self.__nombre = ""
        self.__email = ""
        self.__telefono = ""

        try:
            self.documento = documento
            self.nombre = nombre
            self.email = email
            self.telefono = telefono
            self.validar()
        except (ValidacionError, TypeError, ValueError) as exc:
            logger.exception("Error al construir Cliente.")
            raise ClienteInvalidoError(f"Cliente inválido: {exc}") from exc

        logger.info("Cliente creado: id=%s documento=%s", self.id, self.documento)

    @property
    def documento(self) -> str:
        return self.__documento

    @documento.setter
    def documento(self, valor: str) -> None:
        documento = _texto_obligatorio(valor, "documento", 5, 20)
        if not self.DOCUMENTO_RE.fullmatch(documento):
            raise ValidacionError(
                "El documento solo puede contener letras, números y guion."
            )
        self.__documento = documento.upper()

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        nombre = _texto_obligatorio(valor, "nombre", 3, 100)
        if any(char.isdigit() for char in nombre):
            raise ValidacionError("El nombre no puede contener números.")
        self.__nombre = " ".join(parte.capitalize() for parte in nombre.split())

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, valor: str) -> None:
        email = _texto_obligatorio(valor, "email", 5, 120).lower()
        if not self.EMAIL_RE.fullmatch(email):
            raise ValidacionError("El correo electrónico no tiene un formato válido.")
        self.__email = email

    @property
    def telefono(self) -> str:
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        telefono = str(valor).strip().replace(" ", "")
        if not self.TELEFONO_RE.fullmatch(telefono):
            raise ValidacionError(
                "El teléfono debe contener entre 7 y 15 dígitos; puede iniciar con '+'."
            )
        self.__telefono = telefono

    def validar(self) -> None:
        if not all((self.documento, self.nombre, self.email, self.telefono)):
            raise ClienteInvalidoError("Todos los datos del cliente son obligatorios.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "documento": self.documento,
            "nombre": self.nombre,
            "email": self.email,
            "telefono": self.telefono,
            "creado_en": self.creado_en.isoformat(),
        }

    def __str__(self) -> str:
        return f"{self.nombre} ({self.documento})"


class Servicio(Entidad, ABC):
    """Clase abstracta de los servicios ofrecidos por Software FJ."""

    def __init__(self, nombre: str, tarifa_base: float, disponible: bool = True) -> None:
        super().__init__()
        self._nombre = _texto_obligatorio(nombre, "nombre del servicio", 3, 100)
        self._tarifa_base = _numero_positivo(tarifa_base, "tarifa base")
        self._disponible = bool(disponible)
        self.validar()
        logger.info(
            "Servicio creado: id=%s tipo=%s nombre=%s",
            self.id,
            self.__class__.__name__,
            self.nombre,
        )

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    def cambiar_disponibilidad(self, disponible: bool) -> None:
        if not isinstance(disponible, bool):
            raise ServicioInvalidoError("La disponibilidad debe ser booleana.")
        self._disponible = disponible
        logger.info(
            "Disponibilidad modificada: servicio_id=%s disponible=%s",
            self.id,
            self.disponible,
        )

    @abstractmethod
    def _calcular_subtotal(self, duracion: float) -> float:
        """Implementa el cálculo particular de cada tipo de servicio."""

    @abstractmethod
    def describir(self) -> str:
        """Devuelve la descripción polimórfica del servicio."""

    @overload
    def calcular_costo(self, duracion: float) -> float:
        ...

    @overload
    def calcular_costo(self, duracion: float, impuesto: float) -> float:
        ...

    @overload
    def calcular_costo(
        self, duracion: float, impuesto: float, descuento: float
    ) -> float:
        ...

    def calcular_costo(
        self,
        duracion: float,
        impuesto: float = 0.0,
        descuento: float = 0.0,
    ) -> float:
        """
        Método con variantes sobrecargadas mediante typing.overload.

        impuesto y descuento se expresan como porcentajes entre 0 y 100.
        """
        try:
            horas_o_dias = _numero_positivo(duracion, "duración")
            impuesto_pct = _numero_positivo(
                impuesto, "impuesto", permitir_cero=True
            )
            descuento_pct = _numero_positivo(
                descuento, "descuento", permitir_cero=True
            )
            if impuesto_pct > 100:
                raise ValidacionError("El impuesto no puede superar el 100 %.")
            if descuento_pct > 100:
                raise ValidacionError("El descuento no puede superar el 100 %.")

            subtotal = self._calcular_subtotal(horas_o_dias)
            total_descuento = subtotal * (descuento_pct / 100)
            base_gravable = subtotal - total_descuento
            total = base_gravable * (1 + impuesto_pct / 100)

            if total < 0 or not math.isfinite(total):
                raise ServicioInvalidoError("El cálculo produjo un total inconsistente.")

            logger.info(
                "Costo calculado: servicio_id=%s duración=%s impuesto=%s descuento=%s total=%.2f",
                self.id,
                duracion,
                impuesto,
                descuento,
                total,
            )
            return round(total, 2)
        except (ValidacionError, TypeError, ValueError) as exc:
            logger.exception("No fue posible calcular el costo del servicio %s.", self.id)
            raise ServicioInvalidoError(f"Error en el cálculo del costo: {exc}") from exc

    def validar(self) -> None:
        if not self.nombre:
            raise ServicioInvalidoError("El nombre del servicio es obligatorio.")
        if self.tarifa_base <= 0:
            raise ServicioInvalidoError("La tarifa base debe ser mayor que cero.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "tipo": self.__class__.__name__,
            "nombre": self.nombre,
            "tarifa_base": self.tarifa_base,
            "disponible": self.disponible,
            "descripcion": self.describir(),
            "creado_en": self.creado_en.isoformat(),
        }

    def __str__(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return f"{self.nombre} - {self.__class__.__name__} [{estado}]"


class ReservaSala(Servicio):
    """Servicio especializado para reserva de salas por horas."""

    def __init__(
        self,
        nombre: str,
        tarifa_base: float,
        capacidad: int,
        ubicacion: str,
        tiene_proyector: bool = False,
    ) -> None:
        try:
            self.capacidad = int(capacidad)
            self.ubicacion = _texto_obligatorio(ubicacion, "ubicación", 2, 100)
            self.tiene_proyector = bool(tiene_proyector)
            super().__init__(nombre, tarifa_base)
        except (ValueError, TypeError, ValidacionError) as exc:
            logger.exception("Error al crear servicio ReservaSala.")
            raise ServicioInvalidoError(f"Sala inválida: {exc}") from exc

    def validar(self) -> None:
        super().validar()
        if self.capacidad <= 0 or self.capacidad > 500:
            raise ServicioInvalidoError(
                "La capacidad de la sala debe estar entre 1 y 500 personas."
            )

    def _calcular_subtotal(self, duracion: float) -> float:
        recargo_proyector = 25_000 if self.tiene_proyector else 0
        return self.tarifa_base * duracion + recargo_proyector

    def describir(self) -> str:
        proyector = "con proyector" if self.tiene_proyector else "sin proyector"
        return (
            f"Sala en {self.ubicacion}, capacidad para {self.capacidad} personas, "
            f"{proyector}. Cobro por hora."
        )


class AlquilerEquipo(Servicio):
    """Servicio especializado para alquiler de equipos por días."""

    def __init__(
        self,
        nombre: str,
        tarifa_base: float,
        tipo_equipo: str,
        serial: str,
        deposito: float = 0.0,
    ) -> None:
        try:
            self.tipo_equipo = _texto_obligatorio(
                tipo_equipo, "tipo de equipo", 2, 80
            )
            self.serial = _texto_obligatorio(serial, "serial", 3, 50).upper()
            self.deposito = _numero_positivo(
                deposito, "depósito", permitir_cero=True
            )
            super().__init__(nombre, tarifa_base)
        except (ValueError, TypeError, ValidacionError) as exc:
            logger.exception("Error al crear servicio AlquilerEquipo.")
            raise ServicioInvalidoError(f"Equipo inválido: {exc}") from exc

    def validar(self) -> None:
        super().validar()
        if len(self.serial) < 3:
            raise ServicioInvalidoError("El serial del equipo es demasiado corto.")

    def _calcular_subtotal(self, duracion: float) -> float:
        dias_facturables = math.ceil(duracion)
        return self.tarifa_base * dias_facturables + self.deposito

    def describir(self) -> str:
        return (
            f"Alquiler de {self.tipo_equipo}, serial {self.serial}, "
            f"depósito ${self.deposito:,.0f}. Cobro por día iniciado."
        )


class AsesoriaEspecializada(Servicio):
    """Servicio especializado para asesorías profesionales por horas."""

    MODALIDADES = {"PRESENCIAL", "VIRTUAL", "HÍBRIDA", "HIBRIDA"}

    def __init__(
        self,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        consultor: str,
        modalidad: str,
    ) -> None:
        try:
            self.especialidad = _texto_obligatorio(
                especialidad, "especialidad", 3, 100
            )
            self.consultor = _texto_obligatorio(consultor, "consultor", 3, 100)
            self.modalidad = _texto_obligatorio(
                modalidad, "modalidad", 5, 20
            ).upper()
            super().__init__(nombre, tarifa_base)
        except (ValueError, TypeError, ValidacionError) as exc:
            logger.exception("Error al crear servicio AsesoriaEspecializada.")
            raise ServicioInvalidoError(f"Asesoría inválida: {exc}") from exc

    def validar(self) -> None:
        super().validar()
        if self.modalidad not in self.MODALIDADES:
            raise ServicioInvalidoError(
                "La modalidad debe ser PRESENCIAL, VIRTUAL o HÍBRIDA."
            )

    def _calcular_subtotal(self, duracion: float) -> float:
        # Las primeras 2 horas se cobran a tarifa normal.
        # Las horas adicionales reciben un recargo de especialidad del 15 %.
        horas_normales = min(duracion, 2)
        horas_extra = max(duracion - 2, 0)
        return (
            horas_normales * self.tarifa_base
            + horas_extra * self.tarifa_base * 1.15
        )

    def describir(self) -> str:
        return (
            f"Asesoría en {self.especialidad} con {self.consultor}, "
            f"modalidad {self.modalidad.title()}. Cobro por hora."
        )


class EstadoReserva(Enum):
    PENDIENTE = "Pendiente"
    CONFIRMADA = "Confirmada"
    CANCELADA = "Cancelada"
    PROCESADA = "Procesada"


class Reserva(Entidad):
    """Integra un cliente, un servicio, duración, costo y estado."""

    def __init__(self, cliente: Cliente, servicio: Servicio, duracion: float) -> None:
        super().__init__()
        self.__cliente = cliente
        self.__servicio = servicio
        self.__duracion = 0.0
        self.__estado = EstadoReserva.PENDIENTE
        self.__costo_final: float | None = None
        self.__actualizado_en = datetime.now()

        try:
            self.duracion = duracion
            self.validar()
        except (ValidacionError, TypeError, ValueError) as exc:
            logger.exception("Error al construir Reserva.")
            raise DuracionInvalidaError(f"Reserva inválida: {exc}") from exc

        logger.info(
            "Reserva creada: id=%s cliente_id=%s servicio_id=%s",
            self.id,
            cliente.id,
            servicio.id,
        )

    @property
    def cliente(self) -> Cliente:
        return self.__cliente

    @property
    def servicio(self) -> Servicio:
        return self.__servicio

    @property
    def duracion(self) -> float:
        return self.__duracion

    @duracion.setter
    def duracion(self, valor: float) -> None:
        try:
            duracion = _numero_positivo(valor, "duración")
        except ValidacionError as exc:
            raise DuracionInvalidaError(str(exc)) from exc
        if duracion > 720:
            raise DuracionInvalidaError(
                "La duración no puede superar 720 unidades de tiempo."
            )
        self.__duracion = duracion

    @property
    def estado(self) -> EstadoReserva:
        return self.__estado

    @property
    def costo_final(self) -> float | None:
        return self.__costo_final

    @property
    def actualizado_en(self) -> datetime:
        return self.__actualizado_en

    def _actualizar_estado(self, nuevo_estado: EstadoReserva) -> None:
        anterior = self.__estado
        self.__estado = nuevo_estado
        self.__actualizado_en = datetime.now()
        logger.info(
            "Estado de reserva modificado: reserva_id=%s anterior=%s nuevo=%s",
            self.id,
            anterior.value,
            nuevo_estado.value,
        )

    def confirmar(self) -> None:
        try:
            if self.estado is not EstadoReserva.PENDIENTE:
                raise EstadoReservaError(
                    "Solo una reserva pendiente puede ser confirmada."
                )
            if not self.servicio.disponible:
                raise ServicioNoDisponibleError(
                    f"El servicio '{self.servicio.nombre}' no está disponible."
                )
            self.servicio.cambiar_disponibilidad(False)
            self._actualizar_estado(EstadoReserva.CONFIRMADA)
        except (EstadoReservaError, ServicioNoDisponibleError) as exc:
            logger.exception("No fue posible confirmar la reserva %s.", self.id)
            raise

    def cancelar(self, motivo: str = "Sin motivo especificado") -> None:
        try:
            motivo_limpio = _texto_obligatorio(motivo, "motivo", 3, 300)
            if self.estado is EstadoReserva.PROCESADA:
                raise EstadoReservaError(
                    "Una reserva procesada no puede ser cancelada."
                )
            if self.estado is EstadoReserva.CANCELADA:
                raise EstadoReservaError("La reserva ya se encuentra cancelada.")
            if self.estado is EstadoReserva.CONFIRMADA:
                self.servicio.cambiar_disponibilidad(True)
            self._actualizar_estado(EstadoReserva.CANCELADA)
            logger.info(
                "Reserva cancelada: reserva_id=%s motivo=%s",
                self.id,
                motivo_limpio,
            )
        except (ValidacionError, EstadoReservaError) as exc:
            logger.exception("No fue posible cancelar la reserva %s.", self.id)
            raise

    def procesar(self, impuesto: float = 0.0, descuento: float = 0.0) -> float:
        """Procesa una reserva confirmada y libera el servicio al finalizar."""
        try:
            if self.estado is not EstadoReserva.CONFIRMADA:
                raise EstadoReservaError(
                    "La reserva debe estar confirmada antes de procesarse."
                )
            costo = self.servicio.calcular_costo(
                self.duracion, impuesto, descuento
            )
        except (EstadoReservaError, ServicioInvalidoError) as exc:
            logger.exception("No fue posible procesar la reserva %s.", self.id)
            raise
        else:
            self.__costo_final = costo
            self._actualizar_estado(EstadoReserva.PROCESADA)
            logger.info(
                "Reserva procesada: reserva_id=%s costo_final=%.2f",
                self.id,
                costo,
            )
            return costo
        finally:
            # Si llegó a PROCESADA, el recurso se libera. En caso de error,
            # continúa ocupado para preservar la consistencia.
            if self.estado is EstadoReserva.PROCESADA:
                self.servicio.cambiar_disponibilidad(True)
                logger.debug("Bloque finally ejecutado para reserva %s.", self.id)

    def validar(self) -> None:
        if not isinstance(self.cliente, Cliente):
            raise ValidacionError("La reserva debe asociar un Cliente válido.")
        if not isinstance(self.servicio, Servicio):
            raise ValidacionError("La reserva debe asociar un Servicio válido.")
        if self.duracion <= 0:
            raise DuracionInvalidaError("La duración debe ser mayor que cero.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "cliente": self.cliente.to_dict(),
            "servicio": self.servicio.to_dict(),
            "duracion": self.duracion,
            "estado": self.estado.value,
            "costo_final": self.costo_final,
            "creado_en": self.creado_en.isoformat(),
            "actualizado_en": self.actualizado_en.isoformat(),
        }

    def __str__(self) -> str:
        return (
            f"Reserva #{self.id}: {self.cliente.nombre} / "
            f"{self.servicio.nombre} / {self.estado.value}"
        )
