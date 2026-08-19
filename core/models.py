from django.db import models
from django.contrib.auth.models import User


class Diagnostico(models.Model):
    """Catálogo de diagnósticos — tabla propia (no choices) para poder
    relacionar M2M con las Guías y filtrar cruzado por diagnóstico + situación."""
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=100)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Situacion(models.Model):
    """Categoría de 'caso' o momento del día a día: alimentación, sueño,
    crisis en público, comunicación, escuela, etc."""
    nombre = models.CharField(max_length=100)
    icono = models.CharField(max_length=10, blank=True, help_text="Un emoji, ej: 🍽️")

    class Meta:
        ordering = ["nombre"]
        verbose_name_plural = "Situaciones"

    def __str__(self):
        return self.nombre


class PerfilFamilia(models.Model):
    """Perfil del apoderado/a — ODS 10: permite filtrar apoyo por comuna."""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    comuna = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.usuario.get_full_name() or self.usuario.username} ({self.comuna})"


class Hijo(models.Model):
    """Ficha del niño/a. Su diagnóstico se usa para personalizar qué guías
    y especialistas se le recomiendan primero."""
    familia = models.ForeignKey(PerfilFamilia, on_delete=models.CASCADE, related_name="hijos")
    nombre = models.CharField(max_length=100)
    fecha_nacimiento = models.DateField()
    diagnostico = models.ForeignKey(Diagnostico, on_delete=models.PROTECT, related_name="hijos")
    observaciones = models.TextField(blank=True)

    def __str__(self):
        return f"{self.nombre} — {self.diagnostico.nombre}"


class Guia(models.Model):
    """ODS 4 — Educación de calidad: el corazón de la app.
    Contenido práctico para padres/cuidadores: qué hacer en tal situación,
    rutinas sugeridas, artículos de fondo. Se filtra por diagnóstico Y situación."""

    class Tipo(models.TextChoices):
        GUIA_PRACTICA = "GUIA", "Guía práctica (qué hacer en X caso)"
        RUTINA = "RUTINA", "Rutina paso a paso"
        ARTICULO = "ARTICULO", "Artículo de fondo"

    titulo = models.CharField(max_length=150)
    resumen = models.CharField(max_length=250, help_text="Una línea, se muestra en las tarjetas")
    contenido = models.TextField(help_text="Puedes usar líneas separadas como pasos si es una rutina")
    tipo = models.CharField(max_length=10, choices=Tipo.choices, default=Tipo.GUIA_PRACTICA)
    diagnosticos = models.ManyToManyField(Diagnostico, related_name="guias", blank=True,
                                            help_text="Vacío = aplica a todos los diagnósticos")
    situaciones = models.ManyToManyField(Situacion, related_name="guias", blank=True)
    especialidad_recomendada = models.CharField(
        max_length=10, blank=True,
        choices=[
            ("NEURO", "Neurólogo/a"), ("TO", "Terapeuta ocupacional"),
            ("FONO", "Fonoaudiólogo/a"), ("PSICO", "Psicólogo/a"), ("KINE", "Kinesiólogo/a"),
        ],
        help_text="Si esta guía amerita ver a un especialista, ¿cuál?"
    )

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return self.titulo

    @property
    def pasos(self):
        """Divide el contenido en pasos si es tipo RUTINA (una línea = un paso)."""
        return [p.strip() for p in self.contenido.splitlines() if p.strip()]


class HitoBitacora(models.Model):
    """Seguimiento de progreso del niño/a — ODS 4."""
    hijo = models.ForeignKey(Hijo, on_delete=models.CASCADE, related_name="hitos")
    fecha = models.DateField()
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.hijo.nombre}: {self.titulo} ({self.fecha})"


class Beneficio(models.Model):
    """ODS 10 — Reducción de desigualdades: subsidios y ayudas estatales/municipales."""

    class Ambito(models.TextChoices):
        NACIONAL = "NACIONAL", "Nacional"
        REGIONAL = "REGIONAL", "Regional"
        MUNICIPAL = "MUNICIPAL", "Municipal"

    nombre = models.CharField(max_length=150)
    institucion = models.CharField(max_length=150)
    ambito = models.CharField(max_length=10, choices=Ambito.choices)
    comuna = models.CharField(max_length=100, blank=True, help_text="Solo si es municipal")
    descripcion = models.TextField()
    requisitos = models.TextField()
    url_postulacion = models.URLField(blank=True)

    def __str__(self):
        return self.nombre


class PostulacionBeneficio(models.Model):
    """Registro de la familia postulando a un beneficio — ODS 10."""

    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        POSTULADO = "POSTULADO", "Postulado"
        APROBADO = "APROBADO", "Aprobado"
        RECHAZADO = "RECHAZADO", "Rechazado"

    familia = models.ForeignKey(PerfilFamilia, on_delete=models.CASCADE, related_name="postulaciones")
    beneficio = models.ForeignKey(Beneficio, on_delete=models.CASCADE)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    fecha_actualizacion = models.DateField(auto_now=True)

    def __str__(self):
        return f"{self.familia} → {self.beneficio} ({self.estado})"


class Especialista(models.Model):
    """ODS 3 — Salud y bienestar: directorio de especialistas.
    Nombre de profesionales recomendados, filtrable por especialidad y comuna."""

    class Especialidad(models.TextChoices):
        NEUROLOGO = "NEURO", "Neurólogo/a"
        TERAPEUTA_OCUPACIONAL = "TO", "Terapeuta ocupacional"
        FONOAUDIOLOGO = "FONO", "Fonoaudiólogo/a"
        PSICOLOGO = "PSICO", "Psicólogo/a"
        KINESIOLOGO = "KINE", "Kinesiólogo/a"

    nombre = models.CharField(max_length=150)
    especialidad = models.CharField(max_length=10, choices=Especialidad.choices)
    comuna = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, blank=True)
    atiende_fonasa = models.BooleanField(default=False)
    atiende_isapre = models.BooleanField(default=False)
    agregado_por = models.ForeignKey(
        PerfilFamilia, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="especialistas_agregados",
        help_text="Vacío si fue cargado por un administrador"
    )
    verificado = models.BooleanField(
        default=False,
        help_text="Los aportados por la comunidad parten sin verificar hasta que un admin lo confirme"
    )

    def __str__(self):
        return f"{self.nombre} ({self.get_especialidad_display()})"


class ControlSalud(models.Model):
    """Recordatorio de controles/terapias — ODS 3."""
    hijo = models.ForeignKey(Hijo, on_delete=models.CASCADE, related_name="controles")
    especialista = models.ForeignKey(Especialista, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateTimeField()
    motivo = models.CharField(max_length=150)
    realizado = models.BooleanField(default=False)

    class Meta:
        ordering = ["fecha"]

    def __str__(self):
        return f"{self.hijo.nombre} — {self.motivo} ({self.fecha:%d-%m-%Y})"


class Comentario(models.Model):
    """Comentarios en una Guía — donde las familias piden ayuda puntual
    o cuentan cómo les resultó, generando una mini-comunidad de apoyo."""
    guia = models.ForeignKey(Guia, on_delete=models.CASCADE, related_name="comentarios")
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    texto = models.TextField(max_length=1000)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado"]

    def __str__(self):
        return f"{self.autor.username} en '{self.guia.titulo}'"
