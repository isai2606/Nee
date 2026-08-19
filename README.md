# Apoyo Familias — App de apoyo a familias con hijos TEA, Down y otras condiciones

## Justificación ODS

| ODS | Meta relacionada | Feature en la app |
|---|---|---|
| **4 - Educación de calidad** | 4.5 (eliminar disparidades e igualar acceso a educación para personas con discapacidad) | `RecursoEducativo` (biblioteca de material/actividades filtradas por diagnóstico y edad) + `HitoBitacora` (seguimiento de progreso) |
| **10 - Reducción de las desigualdades** | 10.2 (promover inclusión social/económica) | `Beneficio` + `PostulacionBeneficio` (directorio de subsidios estatales/municipales filtrado por comuna, con seguimiento de postulación) |
| **3 - Salud y bienestar** | 3.8 (cobertura sanitaria universal) | `Especialista` (directorio filtrable por especialidad, comuna, Fonasa/Isapre) + `ControlSalud` (recordatorios de terapias/controles) |

## Modelos (core/models.py)

- `PerfilFamilia` — apoderado/a con su comuna
- `Hijo` — ficha del niño/a con diagnóstico (TEA, Down, TDAH, etc.)
- `RecursoEducativo` — material educativo adaptado
- `HitoBitacora` — bitácora de progreso
- `Beneficio` / `PostulacionBeneficio` — subsidios y su seguimiento
- `Especialista` / `ControlSalud` — directorio de salud y agenda de controles

## Cómo correrlo

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Entra a `/admin/` para cargar datos de prueba mientras armas las vistas/templates.

## Siguientes pasos sugeridos

1. Vistas + templates para registro de apoderado y ficha de hijo/a
2. Vista de "recursos recomendados" filtrando por diagnóstico+edad del hijo (query simple sobre `RecursoEducativo`)
3. Vista de beneficios filtrada por comuna del `PerfilFamilia`
4. Vista de agenda/calendario para `ControlSalud`
5. (opcional) dashboard con gráfico de hitos en el tiempo
