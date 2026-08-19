from datetime import date
from django.db.models import Q, Count
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import (
    Hijo, Guia, Diagnostico, Situacion, Beneficio, Especialista, ControlSalud, Comentario,
)
from .forms import EspecialistaForm, ComentarioForm


def _edad(fecha_nacimiento):
    hoy = date.today()
    return hoy.year - fecha_nacimiento.year - (
        (hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day)
    )


def presentacion(request):
    """Página pública, única, que resume todo el proyecto — pensada para
    mostrarla en la presentación del ramo: qué es, qué ODS cubre, y en qué va."""
    stats = {
        "guias": Guia.objects.count(),
        "diagnosticos_cubiertos": Diagnostico.objects.filter(guias__isnull=False).distinct().count(),
        "diagnosticos_totales": Diagnostico.objects.count(),
        "especialistas": Especialista.objects.count(),
        "especialistas_comunidad": Especialista.objects.filter(agregado_por__isnull=False).count(),
        "beneficios": Beneficio.objects.count(),
        "comentarios": Comentario.objects.count(),
    }
    guias_destacadas = Guia.objects.all()[:3]
    return render(request, "core/presentacion.html", {"stats": stats, "guias_destacadas": guias_destacadas})


@login_required
def dashboard(request):
    familia = request.user.perfilfamilia
    hijos = familia.hijos.all()
    return render(request, "core/dashboard.html", {"familia": familia, "hijos": hijos})


@login_required
def hijo_detail(request, hijo_id):
    hijo = get_object_or_404(Hijo, id=hijo_id, familia__usuario=request.user)
    edad = _edad(hijo.fecha_nacimiento)
    controles = hijo.controles.filter(realizado=False).order_by("fecha")[:5]
    hitos = hijo.hitos.all()[:5]
    guias_recomendadas = Guia.objects.filter(
        Q(diagnosticos=hijo.diagnostico) | Q(diagnosticos__isnull=True)
    ).distinct()[:4]
    return render(request, "core/hijo_detail.html", {
        "hijo": hijo, "edad": edad, "controles": controles, "hitos": hitos,
        "guias_recomendadas": guias_recomendadas,
    })


@login_required
def guias_list(request):
    """ODS 4 — módulo principal: guías/rutinas filtrables por diagnóstico Y situación.
    Cubre los 4 diagnósticos del catálogo (TEA, Down, TDAH, discapacidad motora)."""
    guias = Guia.objects.all()

    diagnostico_id = request.GET.get("diagnostico")
    situacion_id = request.GET.get("situacion")
    tipo = request.GET.get("tipo")
    q = request.GET.get("q", "").strip()

    if diagnostico_id:
        guias = guias.filter(diagnosticos__id=diagnostico_id)
    if situacion_id:
        guias = guias.filter(situaciones__id=situacion_id)
    if tipo:
        guias = guias.filter(tipo=tipo)
    if q:
        guias = guias.filter(Q(titulo__icontains=q) | Q(resumen__icontains=q) | Q(contenido__icontains=q))

    guias = guias.annotate(n_comentarios=Count("comentarios")).distinct()

    return render(request, "core/guias_list.html", {
        "guias": guias,
        "diagnosticos": Diagnostico.objects.all(),
        "situaciones": Situacion.objects.all(),
        "tipos": Guia.Tipo.choices,
        "filtro_diagnostico": diagnostico_id, "filtro_situacion": situacion_id,
        "filtro_tipo": tipo, "filtro_q": q,
    })


@login_required
def guia_detail(request, guia_id):
    guia = get_object_or_404(Guia, id=guia_id)

    if request.method == "POST":
        form = ComentarioForm(request.POST)
        if form.is_valid():
            comentario = form.save(commit=False)
            comentario.guia = guia
            comentario.autor = request.user
            comentario.save()
            return redirect("core:guia_detail", guia_id=guia.id)
    else:
        form = ComentarioForm()

    especialistas_recomendados = None
    if guia.especialidad_recomendada:
        familia = request.user.perfilfamilia
        especialistas_recomendados = Especialista.objects.filter(
            especialidad=guia.especialidad_recomendada, comuna=familia.comuna
        )

    return render(request, "core/guia_detail.html", {
        "guia": guia, "especialistas_recomendados": especialistas_recomendados,
        "comentarios": guia.comentarios.select_related("autor"), "form": form,
    })


@login_required
def beneficios_list(request):
    familia = request.user.perfilfamilia
    beneficios = Beneficio.objects.filter(
        Q(ambito__in=["NACIONAL", "REGIONAL"]) | Q(ambito="MUNICIPAL", comuna=familia.comuna)
    )
    return render(request, "core/beneficios_list.html", {"beneficios": beneficios, "familia": familia})


@login_required
def especialistas_list(request):
    """ODS 3 — directorio comunitario: cualquier usuario puede aportar un especialista,
    que parte como 'no verificado' hasta que un admin lo confirme."""
    especialistas = Especialista.objects.filter(comuna=request.user.perfilfamilia.comuna)
    return render(request, "core/especialistas_list.html", {"especialistas": especialistas})


@login_required
def especialista_create(request):
    if request.method == "POST":
        form = EspecialistaForm(request.POST)
        if form.is_valid():
            especialista = form.save(commit=False)
            especialista.agregado_por = request.user.perfilfamilia
            especialista.verificado = False
            especialista.save()
            return redirect("core:especialistas_list")
    else:
        form = EspecialistaForm(initial={"comuna": request.user.perfilfamilia.comuna})
    return render(request, "core/especialista_form.html", {"form": form})
