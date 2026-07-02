"""Interfaz gráfica profesional construida únicamente con Tkinter/ttk."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, TypeVar

from .demo import SimuladorOperaciones
from .exceptions import SistemaFJError
from .logger_config import logger
from .manager import GestorSistema
from .models import AlquilerEquipo, AsesoriaEspecializada, ReservaSala

T = TypeVar("T")


class AplicacionSoftwareFJ(tk.Tk):
    """Ventana principal del sistema."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Software FJ | Gestión Integral de Clientes, Servicios y Reservas")
        self.geometry("1240x760")
        self.minsize(1080, 680)

        self.gestor = GestorSistema()
        self._cliente_por_etiqueta: dict[str, object] = {}
        self._servicio_por_etiqueta: dict[str, object] = {}

        self._configurar_estilos()
        self._crear_barra_superior()
        self._crear_pestanas()
        self._actualizar_vistas()
        logger.info("Interfaz Tkinter iniciada.")

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self)
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")

        estilo.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
        estilo.configure("Subtitle.TLabel", font=("Segoe UI", 10))
        estilo.configure("CardTitle.TLabel", font=("Segoe UI", 11, "bold"))
        estilo.configure("Metric.TLabel", font=("Segoe UI", 24, "bold"))
        estilo.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=8)
        estilo.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        estilo.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        estilo.configure("TNotebook.Tab", padding=(14, 8))

    def _crear_barra_superior(self) -> None:
        encabezado = ttk.Frame(self, padding=(18, 14))
        encabezado.pack(fill="x")

        textos = ttk.Frame(encabezado)
        textos.pack(side="left", fill="x", expand=True)
        ttk.Label(textos, text="Sistema Integral Software FJ", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            textos,
            text="Gestión orientada a objetos en memoria, con excepciones avanzadas y registro de logs.",
            style="Subtitle.TLabel",
        ).pack(anchor="w")

        ttk.Button(
            encabezado,
            text="Ejecutar simulación",
            style="Accent.TButton",
            command=self._mostrar_simulacion,
        ).pack(side="right", padx=(8, 0))
        ttk.Button(
            encabezado,
            text="Actualizar",
            command=self._actualizar_vistas,
        ).pack(side="right")

    def _crear_pestanas(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.tab_inicio = ttk.Frame(self.notebook, padding=16)
        self.tab_clientes = ttk.Frame(self.notebook, padding=16)
        self.tab_servicios = ttk.Frame(self.notebook, padding=16)
        self.tab_reservas = ttk.Frame(self.notebook, padding=16)
        self.tab_logs = ttk.Frame(self.notebook, padding=16)

        self.notebook.add(self.tab_inicio, text="Resumen")
        self.notebook.add(self.tab_clientes, text="Clientes")
        self.notebook.add(self.tab_servicios, text="Servicios")
        self.notebook.add(self.tab_reservas, text="Reservas")
        self.notebook.add(self.tab_logs, text="Logs")

        self._crear_tab_inicio()
        self._crear_tab_clientes()
        self._crear_tab_servicios()
        self._crear_tab_reservas()
        self._crear_tab_logs()

    def _crear_tab_inicio(self) -> None:
        ttk.Label(
            self.tab_inicio,
            text="Estado general del sistema",
            style="CardTitle.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        self.marco_metricas = ttk.Frame(self.tab_inicio)
        self.marco_metricas.pack(fill="x")

        self.metricas: dict[str, ttk.Label] = {}
        nombres = [
            ("clientes", "Clientes"),
            ("servicios", "Servicios"),
            ("servicios_disponibles", "Disponibles"),
            ("reservas", "Reservas"),
            ("reservas_procesadas", "Procesadas"),
        ]
        for indice, (clave, titulo) in enumerate(nombres):
            tarjeta = ttk.LabelFrame(
                self.marco_metricas, text=titulo, padding=(18, 14)
            )
            tarjeta.grid(row=0, column=indice, padx=6, sticky="nsew")
            self.marco_metricas.columnconfigure(indice, weight=1)
            valor = ttk.Label(tarjeta, text="0", style="Metric.TLabel")
            valor.pack()
            self.metricas[clave] = valor

        informacion = (
            "Este proyecto no usa motores de bases de datos. Todos los clientes, "
            "servicios y reservas se mantienen en listas internas durante la ejecución. "
            "El único almacenamiento en archivo corresponde al registro rotativo de "
            "eventos y errores en logs/software_fj.log."
        )
        caja = ttk.LabelFrame(
            self.tab_inicio, text="Arquitectura y persistencia", padding=16
        )
        caja.pack(fill="x", pady=(22, 0))
        ttk.Label(caja, text=informacion, wraplength=1000, justify="left").pack(
            anchor="w"
        )

        principios = (
            "Abstracción: Entidad y Servicio.  |  Herencia: tres servicios derivados.  |  "
            "Polimorfismo: describir() y cálculo de subtotales.  |  "
            "Encapsulación: propiedades privadas de Cliente y Reserva.  |  "
            "Sobrecarga: typing.overload y singledispatchmethod.  |  "
            "Excepciones: personalizadas, try/except/else/finally y encadenamiento."
        )
        caja2 = ttk.LabelFrame(
            self.tab_inicio, text="Principios implementados", padding=16
        )
        caja2.pack(fill="x", pady=(14, 0))
        ttk.Label(caja2, text=principios, wraplength=1000, justify="left").pack(
            anchor="w"
        )

    def _crear_tab_clientes(self) -> None:
        contenedor = ttk.Panedwindow(self.tab_clientes, orient="horizontal")
        contenedor.pack(fill="both", expand=True)

        formulario = ttk.LabelFrame(contenedor, text="Registrar cliente", padding=14)
        listado = ttk.LabelFrame(contenedor, text="Clientes registrados", padding=10)
        contenedor.add(formulario, weight=1)
        contenedor.add(listado, weight=3)

        self.cliente_documento = tk.StringVar()
        self.cliente_nombre = tk.StringVar()
        self.cliente_email = tk.StringVar()
        self.cliente_telefono = tk.StringVar()

        campos = [
            ("Documento", self.cliente_documento),
            ("Nombre completo", self.cliente_nombre),
            ("Correo electrónico", self.cliente_email),
            ("Teléfono", self.cliente_telefono),
        ]
        for fila, (texto, variable) in enumerate(campos):
            ttk.Label(formulario, text=texto).grid(
                row=fila * 2, column=0, sticky="w", pady=(8, 2)
            )
            ttk.Entry(formulario, textvariable=variable, width=36).grid(
                row=fila * 2 + 1, column=0, sticky="ew"
            )
        formulario.columnconfigure(0, weight=1)

        ttk.Button(
            formulario,
            text="Registrar cliente",
            style="Accent.TButton",
            command=self._registrar_cliente,
        ).grid(row=9, column=0, sticky="ew", pady=(18, 6))
        ttk.Button(
            formulario,
            text="Limpiar campos",
            command=self._limpiar_cliente,
        ).grid(row=10, column=0, sticky="ew")

        columnas = ("id", "documento", "nombre", "email", "telefono")
        self.tree_clientes = ttk.Treeview(
            listado, columns=columnas, show="headings", selectmode="browse"
        )
        anchos = (55, 110, 190, 220, 130)
        for columna, ancho in zip(columnas, anchos):
            self.tree_clientes.heading(columna, text=columna.replace("_", " ").title())
            self.tree_clientes.column(columna, width=ancho, anchor="w")
        self.tree_clientes.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(
            listado, orient="vertical", command=self.tree_clientes.yview
        )
        scroll.pack(side="right", fill="y")
        self.tree_clientes.configure(yscrollcommand=scroll.set)

    def _crear_tab_servicios(self) -> None:
        contenedor = ttk.Panedwindow(self.tab_servicios, orient="horizontal")
        contenedor.pack(fill="both", expand=True)

        formulario = ttk.LabelFrame(contenedor, text="Crear servicio", padding=14)
        listado = ttk.LabelFrame(contenedor, text="Servicios registrados", padding=10)
        contenedor.add(formulario, weight=1)
        contenedor.add(listado, weight=3)

        self.servicio_tipo = tk.StringVar(value="Reserva de sala")
        self.servicio_nombre = tk.StringVar()
        self.servicio_tarifa = tk.StringVar()
        self.servicio_extra1 = tk.StringVar()
        self.servicio_extra2 = tk.StringVar()
        self.servicio_extra3 = tk.StringVar()

        ttk.Label(formulario, text="Tipo de servicio").grid(
            row=0, column=0, sticky="w", pady=(4, 2)
        )
        combo = ttk.Combobox(
            formulario,
            textvariable=self.servicio_tipo,
            values=("Reserva de sala", "Alquiler de equipo", "Asesoría especializada"),
            state="readonly",
            width=33,
        )
        combo.grid(row=1, column=0, sticky="ew")
        combo.bind("<<ComboboxSelected>>", lambda _event: self._cambiar_campos_servicio())

        ttk.Label(formulario, text="Nombre del servicio").grid(
            row=2, column=0, sticky="w", pady=(8, 2)
        )
        ttk.Entry(formulario, textvariable=self.servicio_nombre).grid(
            row=3, column=0, sticky="ew"
        )
        ttk.Label(formulario, text="Tarifa base").grid(
            row=4, column=0, sticky="w", pady=(8, 2)
        )
        ttk.Entry(formulario, textvariable=self.servicio_tarifa).grid(
            row=5, column=0, sticky="ew"
        )

        self.lbl_extra1 = ttk.Label(formulario)
        self.lbl_extra1.grid(row=6, column=0, sticky="w", pady=(8, 2))
        ttk.Entry(formulario, textvariable=self.servicio_extra1).grid(
            row=7, column=0, sticky="ew"
        )
        self.lbl_extra2 = ttk.Label(formulario)
        self.lbl_extra2.grid(row=8, column=0, sticky="w", pady=(8, 2))
        ttk.Entry(formulario, textvariable=self.servicio_extra2).grid(
            row=9, column=0, sticky="ew"
        )
        self.lbl_extra3 = ttk.Label(formulario)
        self.lbl_extra3.grid(row=10, column=0, sticky="w", pady=(8, 2))
        self.entry_extra3 = ttk.Entry(formulario, textvariable=self.servicio_extra3)
        self.entry_extra3.grid(row=11, column=0, sticky="ew")

        ttk.Button(
            formulario,
            text="Crear servicio",
            style="Accent.TButton",
            command=self._registrar_servicio,
        ).grid(row=12, column=0, sticky="ew", pady=(18, 6))
        ttk.Button(
            formulario, text="Limpiar campos", command=self._limpiar_servicio
        ).grid(row=13, column=0, sticky="ew")
        formulario.columnconfigure(0, weight=1)
        self._cambiar_campos_servicio()

        columnas = ("id", "tipo", "nombre", "tarifa", "disponible", "descripcion")
        self.tree_servicios = ttk.Treeview(
            listado, columns=columnas, show="headings", selectmode="browse"
        )
        anchos = (50, 145, 170, 100, 80, 360)
        for columna, ancho in zip(columnas, anchos):
            self.tree_servicios.heading(columna, text=columna.title())
            self.tree_servicios.column(columna, width=ancho, anchor="w")
        self.tree_servicios.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(
            listado, orient="vertical", command=self.tree_servicios.yview
        )
        scroll.pack(side="right", fill="y")
        self.tree_servicios.configure(yscrollcommand=scroll.set)

    def _crear_tab_reservas(self) -> None:
        superior = ttk.LabelFrame(
            self.tab_reservas, text="Nueva reserva", padding=12
        )
        superior.pack(fill="x")

        self.reserva_cliente = tk.StringVar()
        self.reserva_servicio = tk.StringVar()
        self.reserva_duracion = tk.StringVar(value="1")
        self.reserva_impuesto = tk.StringVar(value="0")
        self.reserva_descuento = tk.StringVar(value="0")

        etiquetas = [
            ("Cliente", self.reserva_cliente),
            ("Servicio", self.reserva_servicio),
            ("Duración", self.reserva_duracion),
            ("Impuesto %", self.reserva_impuesto),
            ("Descuento %", self.reserva_descuento),
        ]
        for columna, (texto, variable) in enumerate(etiquetas):
            ttk.Label(superior, text=texto).grid(
                row=0, column=columna, sticky="w", padx=5
            )
            if texto in {"Cliente", "Servicio"}:
                widget = ttk.Combobox(
                    superior, textvariable=variable, state="readonly", width=28
                )
                if texto == "Cliente":
                    self.combo_clientes = widget
                else:
                    self.combo_servicios = widget
            else:
                widget = ttk.Entry(superior, textvariable=variable, width=13)
            widget.grid(row=1, column=columna, sticky="ew", padx=5, pady=(2, 8))
            superior.columnconfigure(columna, weight=1)

        ttk.Button(
            superior,
            text="Crear reserva",
            style="Accent.TButton",
            command=self._crear_reserva,
        ).grid(row=2, column=0, columnspan=5, sticky="ew", padx=5)

        listado = ttk.LabelFrame(
            self.tab_reservas, text="Reservas registradas", padding=10
        )
        listado.pack(fill="both", expand=True, pady=(12, 0))

        columnas = (
            "id",
            "cliente",
            "servicio",
            "duracion",
            "estado",
            "costo",
        )
        self.tree_reservas = ttk.Treeview(
            listado, columns=columnas, show="headings", selectmode="browse"
        )
        anchos = (55, 190, 190, 85, 110, 120)
        for columna, ancho in zip(columnas, anchos):
            self.tree_reservas.heading(columna, text=columna.title())
            self.tree_reservas.column(columna, width=ancho, anchor="w")
        self.tree_reservas.pack(fill="both", expand=True)

        acciones = ttk.Frame(listado)
        acciones.pack(fill="x", pady=(10, 0))
        ttk.Button(
            acciones, text="Confirmar", command=self._confirmar_reserva
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            acciones, text="Procesar", command=self._procesar_reserva
        ).pack(side="left", padx=6)
        ttk.Button(
            acciones, text="Cancelar", command=self._cancelar_reserva
        ).pack(side="left", padx=6)
        ttk.Button(
            acciones, text="Calcular costo", command=self._calcular_reserva
        ).pack(side="left", padx=6)

    def _crear_tab_logs(self) -> None:
        barra = ttk.Frame(self.tab_logs)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Label(
            barra,
            text="Registro rotativo de eventos y errores",
            style="CardTitle.TLabel",
        ).pack(side="left")
        ttk.Button(barra, text="Recargar", command=self._cargar_logs).pack(
            side="right"
        )

        self.texto_logs = tk.Text(
            self.tab_logs,
            wrap="none",
            font=("Consolas", 9),
            state="disabled",
        )
        self.texto_logs.pack(fill="both", expand=True)

    def _ejecutar_seguro(
        self,
        accion: Callable[[], T],
        mensaje_exito: str | None = None,
    ) -> T | None:
        """Centraliza try/except/else/finally para que la GUI nunca se detenga."""
        try:
            resultado = accion()
        except SistemaFJError as exc:
            logger.exception("Error controlado desde la interfaz.")
            messagebox.showerror("Operación no válida", str(exc), parent=self)
            return None
        except Exception as exc:
            logger.exception("Error inesperado desde la interfaz.")
            messagebox.showerror(
                "Error inesperado",
                f"La operación no pudo completarse, pero el sistema continúa activo.\n\n{exc}",
                parent=self,
            )
            return None
        else:
            if mensaje_exito:
                messagebox.showinfo("Operación exitosa", mensaje_exito, parent=self)
            return resultado
        finally:
            self._actualizar_vistas()

    def _registrar_cliente(self) -> None:
        cliente = self._ejecutar_seguro(
            lambda: self.gestor.registrar_cliente(
                self.cliente_documento.get(),
                self.cliente_nombre.get(),
                self.cliente_email.get(),
                self.cliente_telefono.get(),
            ),
            "Cliente registrado correctamente.",
        )
        if cliente is not None:
            self._limpiar_cliente()

    def _registrar_servicio(self) -> None:
        def accion():
            tipo = self.servicio_tipo.get()
            nombre = self.servicio_nombre.get()
            tarifa = self.servicio_tarifa.get()
            extra1 = self.servicio_extra1.get()
            extra2 = self.servicio_extra2.get()
            extra3 = self.servicio_extra3.get()

            if tipo == "Reserva de sala":
                proyector = extra3.strip().lower() in {"sí", "si", "s", "1", "true"}
                return self.gestor.crear_sala(
                    nombre, tarifa, int(extra1), extra2, proyector
                )
            if tipo == "Alquiler de equipo":
                return self.gestor.crear_equipo(
                    nombre, tarifa, extra1, extra2, extra3 or 0
                )
            return self.gestor.crear_asesoria(
                nombre, tarifa, extra1, extra2, extra3
            )

        servicio = self._ejecutar_seguro(
            accion, "Servicio creado correctamente."
        )
        if servicio is not None:
            self._limpiar_servicio()

    def _crear_reserva(self) -> None:
        def accion():
            cliente = self._cliente_por_etiqueta[self.reserva_cliente.get()]
            servicio = self._servicio_por_etiqueta[self.reserva_servicio.get()]
            return self.gestor.crear_reserva(
                cliente, servicio, self.reserva_duracion.get()
            )

        reserva = self._ejecutar_seguro(
            accion, "Reserva creada en estado Pendiente."
        )
        if reserva is not None:
            self.reserva_duracion.set("1")

    def _obtener_reserva_seleccionada(self):
        seleccion = self.tree_reservas.selection()
        if not seleccion:
            raise SistemaFJError("Seleccione una reserva en la tabla.")
        valores = self.tree_reservas.item(seleccion[0], "values")
        return self.gestor.obtener_reserva(int(valores[0]))

    def _confirmar_reserva(self) -> None:
        def accion():
            reserva = self._obtener_reserva_seleccionada()
            reserva.confirmar()
            return reserva

        self._ejecutar_seguro(accion, "Reserva confirmada.")

    def _procesar_reserva(self) -> None:
        def accion():
            reserva = self._obtener_reserva_seleccionada()
            return reserva.procesar(
                self.reserva_impuesto.get(),
                self.reserva_descuento.get(),
            )

        costo = self._ejecutar_seguro(accion)
        if costo is not None:
            messagebox.showinfo(
                "Reserva procesada",
                f"Costo final: ${costo:,.2f}",
                parent=self,
            )

    def _cancelar_reserva(self) -> None:
        def accion():
            reserva = self._obtener_reserva_seleccionada()
            reserva.cancelar("Cancelación solicitada desde la interfaz")
            return reserva

        self._ejecutar_seguro(accion, "Reserva cancelada.")

    def _calcular_reserva(self) -> None:
        def accion():
            reserva = self._obtener_reserva_seleccionada()
            return reserva.servicio.calcular_costo(
                reserva.duracion,
                self.reserva_impuesto.get(),
                self.reserva_descuento.get(),
            )

        costo = self._ejecutar_seguro(accion)
        if costo is not None:
            messagebox.showinfo(
                "Cálculo de costo",
                f"Costo estimado: ${costo:,.2f}",
                parent=self,
            )

    def _mostrar_simulacion(self) -> None:
        try:
            resultados = SimuladorOperaciones().ejecutar()
        except Exception as exc:
            logger.exception("La simulación general produjo un error inesperado.")
            messagebox.showerror(
                "Simulación",
                f"No fue posible completar la simulación: {exc}",
                parent=self,
            )
            return

        ventana = tk.Toplevel(self)
        ventana.title("Resultado de las operaciones simuladas")
        ventana.geometry("980x560")
        ventana.transient(self)

        columnas = ("numero", "resultado", "operacion", "detalle")
        tree = ttk.Treeview(ventana, columns=columnas, show="headings")
        tree.heading("numero", text="#")
        tree.heading("resultado", text="Resultado")
        tree.heading("operacion", text="Operación")
        tree.heading("detalle", text="Detalle")
        tree.column("numero", width=45, anchor="center")
        tree.column("resultado", width=90, anchor="center")
        tree.column("operacion", width=260)
        tree.column("detalle", width=520)
        tree.pack(fill="both", expand=True, padx=12, pady=12)

        for resultado in resultados:
            tree.insert(
                "",
                "end",
                values=(
                    resultado.numero,
                    "Correcta" if resultado.exitosa else "Revisar",
                    resultado.nombre,
                    resultado.detalle,
                ),
            )

        total = len(resultados)
        correctas = sum(r.exitosa for r in resultados)
        ttk.Label(
            ventana,
            text=f"Operaciones controladas correctamente: {correctas} de {total}",
            style="CardTitle.TLabel",
        ).pack(anchor="e", padx=12, pady=(0, 12))

        self._cargar_logs()

    def _cambiar_campos_servicio(self) -> None:
        tipo = self.servicio_tipo.get()
        if tipo == "Reserva de sala":
            textos = ("Capacidad", "Ubicación", "¿Tiene proyector? (sí/no)")
        elif tipo == "Alquiler de equipo":
            textos = ("Tipo de equipo", "Serial", "Depósito")
        else:
            textos = ("Especialidad", "Consultor", "Modalidad")
        self.lbl_extra1.configure(text=textos[0])
        self.lbl_extra2.configure(text=textos[1])
        self.lbl_extra3.configure(text=textos[2])

    def _limpiar_cliente(self) -> None:
        for variable in (
            self.cliente_documento,
            self.cliente_nombre,
            self.cliente_email,
            self.cliente_telefono,
        ):
            variable.set("")

    def _limpiar_servicio(self) -> None:
        for variable in (
            self.servicio_nombre,
            self.servicio_tarifa,
            self.servicio_extra1,
            self.servicio_extra2,
            self.servicio_extra3,
        ):
            variable.set("")

    @staticmethod
    def _limpiar_tree(tree: ttk.Treeview) -> None:
        for item in tree.get_children():
            tree.delete(item)

    def _actualizar_vistas(self) -> None:
        if not hasattr(self, "tree_clientes"):
            return

        resumen = self.gestor.resumen()
        for clave, etiqueta in self.metricas.items():
            etiqueta.configure(text=str(resumen.get(clave, 0)))

        self._limpiar_tree(self.tree_clientes)
        for cliente in self.gestor.clientes:
            self.tree_clientes.insert(
                "",
                "end",
                values=(
                    cliente.id,
                    cliente.documento,
                    cliente.nombre,
                    cliente.email,
                    cliente.telefono,
                ),
            )

        self._limpiar_tree(self.tree_servicios)
        for servicio in self.gestor.servicios:
            self.tree_servicios.insert(
                "",
                "end",
                values=(
                    servicio.id,
                    servicio.__class__.__name__,
                    servicio.nombre,
                    f"${servicio.tarifa_base:,.2f}",
                    "Sí" if servicio.disponible else "No",
                    servicio.describir(),
                ),
            )

        self._limpiar_tree(self.tree_reservas)
        for reserva in self.gestor.reservas:
            costo = (
                f"${reserva.costo_final:,.2f}"
                if reserva.costo_final is not None
                else "Pendiente"
            )
            self.tree_reservas.insert(
                "",
                "end",
                values=(
                    reserva.id,
                    reserva.cliente.nombre,
                    reserva.servicio.nombre,
                    reserva.duracion,
                    reserva.estado.value,
                    costo,
                ),
            )

        self._cliente_por_etiqueta = {
            f"{c.id} | {c.nombre} | {c.documento}": c for c in self.gestor.clientes
        }
        self._servicio_por_etiqueta = {
            f"{s.id} | {s.nombre} | {'Disponible' if s.disponible else 'Ocupado'}": s
            for s in self.gestor.servicios
        }
        clientes = tuple(self._cliente_por_etiqueta)
        servicios = tuple(self._servicio_por_etiqueta)
        self.combo_clientes.configure(values=clientes)
        self.combo_servicios.configure(values=servicios)

        if self.reserva_cliente.get() not in self._cliente_por_etiqueta:
            self.reserva_cliente.set(clientes[0] if clientes else "")
        if self.reserva_servicio.get() not in self._servicio_por_etiqueta:
            self.reserva_servicio.set(servicios[0] if servicios else "")

        self._cargar_logs()

    def _cargar_logs(self) -> None:
        if not hasattr(self, "texto_logs"):
            return
        ruta = Path(__file__).resolve().parent.parent / "logs" / "software_fj.log"
        try:
            contenido = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
            # Se muestran las últimas 400 líneas para conservar fluidez.
            lineas = contenido.splitlines()[-400:]
            texto = "\n".join(lineas) or "Aún no existen eventos registrados."
        except OSError as exc:
            texto = f"No fue posible leer el archivo de logs: {exc}"

        self.texto_logs.configure(state="normal")
        self.texto_logs.delete("1.0", "end")
        self.texto_logs.insert("1.0", texto)
        self.texto_logs.see("end")
        self.texto_logs.configure(state="disabled")


def ejecutar_gui() -> None:
    app = AplicacionSoftwareFJ()
    app.mainloop()
