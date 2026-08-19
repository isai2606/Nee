from django.contrib import admin
from .models import (
    Diagnostico, Situacion, PerfilFamilia, Hijo, Guia, HitoBitacora,
    Beneficio, PostulacionBeneficio, Especialista, ControlSalud, Comentario,
)


@admin.register(Diagnostico)
class DiagnosticoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre")


@admin.register(Situacion)
class SituacionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "icono")


@admin.register(PerfilFamilia)
class PerfilFamiliaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "comuna", "telefono")
    search_fields = ("usuario__username", "comuna")


@admin.register(Hijo)
class HijoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "familia", "diagnostico", "fecha_nacimiento")
    list_filter = ("diagnostico",)
    search_fields = ("nombre",)


@admin.register(Guia)
class GuiaAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "especialidad_recomendada")
    list_filter = ("tipo", "diagnosticos", "situaciones")
    search_fields = ("titulo", "resumen", "contenido")
    filter_horizontal = ("diagnosticos", "situaciones")


@admin.register(HitoBitacora)
class HitoBitacoraAdmin(admin.ModelAdmin):
    list_display = ("hijo", "titulo", "fecha")
    list_filter = ("fecha",)


@admin.register(Beneficio)
class BeneficioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "institucion", "ambito", "comuna")
    list_filter = ("ambito",)
    search_fields = ("nombre", "comuna")


@admin.register(PostulacionBeneficio)
class PostulacionBeneficioAdmin(admin.ModelAdmin):
    list_display = ("familia", "beneficio", "estado", "fecha_actualizacion")
    list_filter = ("estado",)


@admin.register(Especialista)
class EspecialistaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "especialidad", "comuna", "verificado", "agregado_por")
    list_filter = ("especialidad", "comuna", "verificado")
    actions = ["marcar_verificado"]

    @admin.action(description="Marcar como verificado")
    def marcar_verificado(self, request, queryset):
        queryset.update(verificado=True)


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ("guia", "autor", "creado")
    list_filter = ("creado",)


@admin.register(ControlSalud)
class ControlSaludAdmin(admin.ModelAdmin):
    list_display = ("hijo", "motivo", "fecha", "realizado", "especialista")
    list_filter = ("realizado",)
