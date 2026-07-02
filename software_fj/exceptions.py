"""Excepciones personalizadas del Sistema Software FJ."""


class SistemaFJError(Exception):
    """Excepción base controlada del sistema."""


class ValidacionError(SistemaFJError):
    """Se produce cuando un dato no cumple las reglas de validación."""


class ClienteInvalidoError(ValidacionError):
    """Indica que no fue posible crear o actualizar un cliente."""


class ServicioInvalidoError(ValidacionError):
    """Indica que un servicio contiene parámetros inválidos."""


class DuracionInvalidaError(ValidacionError):
    """Indica que la duración de una reserva no es válida."""


class ServicioNoDisponibleError(SistemaFJError):
    """Se produce al intentar reservar un servicio no disponible."""


class ReservaError(SistemaFJError):
    """Excepción base de las operaciones asociadas a reservas."""


class EstadoReservaError(ReservaError):
    """Indica una transición de estado no permitida."""


class RecursoDuplicadoError(SistemaFJError):
    """Se produce cuando se intenta registrar un recurso duplicado."""


class RecursoNoEncontradoError(SistemaFJError):
    """Se produce cuando no existe un recurso solicitado."""


class OperacionNoPermitidaError(SistemaFJError):
    """Se produce al ejecutar una operación prohibida por las reglas de negocio."""
