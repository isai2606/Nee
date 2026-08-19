from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import (
    PerfilFamilia, Hijo, Diagnostico, Situacion, Guia,
    Beneficio, Especialista, ControlSalud, HitoBitacora, Comentario
)


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        # --- Catálogos base ---
        diagnosticos = {}
        for codigo, nombre in [
            ("TEA", "Trastorno del Espectro Autista"),
            ("DOWN", "Síndrome de Down"),
            ("TDAH", "Déficit atencional / hiperactividad"),
            ("MOTORA", "Discapacidad motora"),
        ]:
            d, _ = Diagnostico.objects.get_or_create(codigo=codigo, defaults={"nombre": nombre})
            diagnosticos[codigo] = d

        situaciones = {}
        for nombre, icono in [
            ("Alimentación", "🍽️"), ("Sueño", "😴"), ("Comunicación", "🗣️"),
            ("Crisis en público", "😖"), ("Escuela y aprendizaje", "🏫"), ("Emociones", "❤️"),
        ]:
            s, _ = Situacion.objects.get_or_create(nombre=nombre, defaults={"icono": icono})
            situaciones[nombre] = s

        # --- Usuario demo ---
        user, _ = User.objects.get_or_create(username="mama_valentina", defaults={"first_name": "Valentina"})
        user.set_password("demo1234")
        user.save()
        familia, _ = PerfilFamilia.objects.get_or_create(usuario=user, defaults={"comuna": "La Pintana"})
        hijo, _ = Hijo.objects.get_or_create(
            familia=familia, nombre="Martina",
            defaults={"fecha_nacimiento": date(2019, 3, 10), "diagnostico": diagnosticos["TEA"]}
        )

        # --- Guías ---
        g1, _ = Guia.objects.get_or_create(
            titulo="Mi hijo/a tiene una crisis (meltdown) en un lugar público, ¿qué hago?",
            defaults=dict(
                resumen="Pasos concretos para acompañar una crisis sensorial sin escalar la situación.",
                tipo="GUIA",
                contenido=(
                    "Baja tu propio tono de voz y evita hacer más preguntas durante la crisis.\n"
                    "Busca reducir estímulos: aléjate del ruido/luces si es posible, no fuerces contacto visual.\n"
                    "No trates de razonar en ese momento; el cerebro está en modo sobrecarga, no de rebeldía.\n"
                    "Si tiene un objeto sensorial de calma (peluche, audífonos), ofrécelo sin insistir.\n"
                    "Una vez que pase, valida lo que sintió antes de hablar de lo ocurrido.\n"
                    "Ignora los comentarios de terceros: tu prioridad es tu hijo/a, no la opinión de desconocidos."
                ),
                especialidad_recomendada="PSICO",
            )
        )
        g1.diagnosticos.set([diagnosticos["TEA"], diagnosticos["TDAH"]])
        g1.situaciones.set([situaciones["Crisis en público"], situaciones["Emociones"]])

        g2, _ = Guia.objects.get_or_create(
            titulo="Rutina visual para la hora de dormir",
            defaults=dict(
                resumen="Secuencia simple y predecible que ayuda a bajar la ansiedad antes de dormir.",
                tipo="RUTINA",
                contenido=(
                    "Baño tibio, 15-20 minutos antes de acostarse.\n"
                    "Pijama y luces bajas en la pieza.\n"
                    "Leer el mismo cuento o mirar las mismas 3 láminas todas las noches.\n"
                    "Frase fija de despedida, siempre igual (ej: 'buenas noches, te quiero, mañana nos vemos').\n"
                    "Objeto de apego junto a la cama.\n"
                    "Salir de la pieza con la luz igual todas las noches (no cambiar el orden)."
                ),
            )
        )
        g2.diagnosticos.set([diagnosticos["TEA"], diagnosticos["DOWN"]])
        g2.situaciones.set([situaciones["Sueño"]])

        g3, _ = Guia.objects.get_or_create(
            titulo="No quiere comer ciertos alimentos por su textura",
            defaults=dict(
                resumen="La selectividad alimentaria es común en TEA y no se resuelve a la fuerza.",
                tipo="GUIA",
                contenido=(
                    "No obligues a comer un alimento nuevo; puede generar más rechazo a largo plazo.\n"
                    "Introduce alimentos nuevos junto a uno que ya le guste, sin presión de comerlo.\n"
                    "La exposición repetida (verlo, tocarlo, olerlo) sin exigir que lo coma también cuenta como avance.\n"
                    "Evalúa si hay un patrón de textura (crujiente, blando, mezclado) que rechaza siempre.\n"
                    "Si la dieta se reduce mucho, consulta con un fonoaudiólogo especializado en alimentación."
                ),
                especialidad_recomendada="FONO",
            )
        )
        g3.diagnosticos.set([diagnosticos["TEA"]])
        g3.situaciones.set([situaciones["Alimentación"]])

        g4, _ = Guia.objects.get_or_create(
            titulo="Cómo pedir apoyo (PIE) en el colegio",
            defaults=dict(
                resumen="Qué es el Programa de Integración Escolar y cómo solicitarlo.",
                tipo="ARTICULO",
                contenido=(
                    "El PIE es una estrategia del Mineduc para apoyar a estudiantes con necesidades educativas especiales dentro de la educación regular.\n"
                    "El colegio debe evaluar al estudiante mediante un profesional competente (psicólogo, fonoaudiólogo, etc.) para determinar si accede al programa.\n"
                    "Como apoderado puedes solicitar formalmente esta evaluación a través de dirección o UTP.\n"
                    "El PIE incluye horas de apoyo especializado dentro y fuera del aula, y adecuaciones curriculares si son necesarias."
                ),
            )
        )
        g4.diagnosticos.set([])  # aplica a todos
        g4.situaciones.set([situaciones["Escuela y aprendizaje"]])

        g5, _ = Guia.objects.get_or_create(
            titulo="Estimulación temprana en niños con Síndrome de Down",
            defaults=dict(
                resumen="Actividades simples para reforzar tono muscular y comunicación desde bebés.",
                tipo="RUTINA",
                contenido=(
                    "Masajes suaves en brazos y piernas para estimular el tono muscular, 5 minutos al día.\n"
                    "Cantar y nombrar objetos cotidianos en voz clara y pausada.\n"
                    "Practicar el gateo con apoyo, aunque tome más tiempo que en otros niños.\n"
                    "Usar gestos simples (como señalar) junto con palabras, para reforzar comunicación temprana.\n"
                    "Consultar con un kinesiólogo para un plan de estimulación motora personalizado."
                ),
                especialidad_recomendada="KINE",
            )
        )
        g5.diagnosticos.set([diagnosticos["DOWN"]])
        g5.situaciones.set([situaciones["Comunicación"]])

        g6, _ = Guia.objects.get_or_create(
            titulo="Estrategias para la sala de clases con niños TDAH",
            defaults=dict(
                resumen="Cómo ayudar a que la concentración y las instrucciones les hagan sentido.",
                tipo="GUIA",
                contenido=(
                    "Divide las tareas largas en pasos cortos y celebra cada paso cumplido.\n"
                    "Ubica al niño/a cerca del profesor y lejos de ventanas o puertas.\n"
                    "Da instrucciones de una en una, no varias juntas.\n"
                    "Permite pausas activas cortas entre actividades largas.\n"
                    "Usa temporizadores visuales para que dimensione cuánto falta para terminar algo."
                ),
                especialidad_recomendada="PSICO",
            )
        )
        g6.diagnosticos.set([diagnosticos["TDAH"]])
        g6.situaciones.set([situaciones["Escuela y aprendizaje"]])

        g7, _ = Guia.objects.get_or_create(
            titulo="Adaptar el hogar para un niño/a con discapacidad motora",
            defaults=dict(
                resumen="Ajustes simples en la casa que dan más autonomía en el día a día.",
                tipo="GUIA",
                contenido=(
                    "Despeja pasillos y evita alfombras sueltas que dificulten el desplazamiento.\n"
                    "Ubica objetos de uso frecuente a una altura que pueda alcanzar solo/a.\n"
                    "Considera barras de apoyo en el baño si ya camina con asistencia.\n"
                    "Coordina con un terapeuta ocupacional una evaluación de accesibilidad del hogar.\n"
                    "Fomenta tareas simples que pueda hacer de forma autónoma, sin apurar el proceso."
                ),
                especialidad_recomendada="TO",
            )
        )
        g7.diagnosticos.set([diagnosticos["MOTORA"]])
        g7.situaciones.set([situaciones["Emociones"]])

        g8, _ = Guia.objects.get_or_create(
            titulo="Cómo explicarle a hermanos/as por qué su hermano/a es distinto/a",
            defaults=dict(
                resumen="Ideas para conversar el diagnóstico con otros hijos, sin generar comparaciones injustas.",
                tipo="ARTICULO",
                contenido=(
                    "Usa un lenguaje simple y honesto, adecuado a la edad del hermano/a.\n"
                    "Evita comparar logros entre hermanos; cada uno tiene su propio ritmo.\n"
                    "Dales espacio para expresar frustración o vergüenza sin sentirse culpables por eso.\n"
                    "Involúcralos en actividades conjuntas que ambos puedan disfrutar a su manera."
                ),
            )
        )
        g8.diagnosticos.set([])  # aplica a todos
        g8.situaciones.set([situaciones["Emociones"]])

        # --- Beneficios, especialistas, hitos, controles ---
        Beneficio.objects.get_or_create(
            nombre="Subsidio de Discapacidad Mental",
            defaults=dict(institucion="IPS", ambito="NACIONAL",
                          descripcion="Aporte monetario mensual para menores de 18 años con discapacidad mental.",
                          requisitos="Contar con Credencial de Discapacidad vigente.")
        )
        esp, _ = Especialista.objects.get_or_create(
            nombre="Dra. Carolina Muñoz", especialidad="NEURO", comuna="La Pintana",
            defaults=dict(telefono="+56 9 1234 5678", atiende_fonasa=True)
        )
        Especialista.objects.get_or_create(
            nombre="Ps. Daniela Rojas", especialidad="PSICO", comuna="La Pintana",
            defaults=dict(telefono="+56 9 8765 4321", atiende_fonasa=True)
        )
        ControlSalud.objects.get_or_create(
            hijo=hijo, motivo="Control neurológico semestral", especialista=esp,
            defaults=dict(fecha=date.today() + timedelta(days=10))
        )
        HitoBitacora.objects.get_or_create(
            hijo=hijo, titulo="Primeras palabras con apoyo de PECS", fecha=date.today() - timedelta(days=15)
        )

        # --- Segundo usuario (para mostrar comentarios de más de una persona) ---
        user2, _ = User.objects.get_or_create(username="papa_ignacio", defaults={"first_name": "Ignacio"})
        user2.set_password("demo1234")
        user2.save()
        familia2, _ = PerfilFamilia.objects.get_or_create(usuario=user2, defaults={"comuna": "La Pintana"})

        Comentario.objects.get_or_create(
            guia=g1, autor=user,
            defaults={"texto": "Esto nos ayudó muchísimo la semana pasada en el supermercado. Antes no sabía "
                                "qué hacer aparte de intentar calmarla hablando más fuerte, y era peor."}
        )
        Comentario.objects.get_or_create(
            guia=g1, autor=user2,
            defaults={"texto": "¿Alguien tiene tips para cuando la crisis es en el auto y no puedo alejarme del ruido?"}
        )
        Comentario.objects.get_or_create(
            guia=g2, autor=user2,
            defaults={"texto": "Llevamos 2 semanas con esta rutina y notamos que se demora menos en dormirse."}
        )

        # --- Especialista aportado por la comunidad (sin verificar aún) ---
        Especialista.objects.get_or_create(
            nombre="TO Francisca Herrera", especialidad="TO", comuna="La Pintana",
            defaults=dict(telefono="+56 9 5555 1122", atiende_fonasa=True,
                          agregado_por=familia2, verificado=False)
        )

        self.stdout.write(self.style.SUCCESS("Datos demo cargados. Usuarios: mama_valentina / demo1234, papa_ignacio / demo1234"))
