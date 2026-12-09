
import os
import gradio as gr
import tempfile
from google import genai


# ==================================
# AIS - ASSISTANT INTELLIGENT SPORT
# ==================================

SPORTS = {
    "Athlétisme": [
        ("Course légère", "Préparer le corps à l'effort."),
        ("Travail de posture", "Améliorer la position du corps."),
        ("Coordination", "Coordonner les bras et les jambes."),
        ("Course de vitesse", "Développer la vitesse.")
    ],
    "Football": [
        ("Conduite de balle", "Maîtriser le ballon."),
        ("Passes courtes", "Améliorer la précision."),
        ("Conservation du ballon", "Développer le jeu collectif."),
        ("Mini-match", "Appliquer les techniques apprises.")
    ],
    "Basketball": [
        ("Dribble", "Maîtriser le ballon."),
        ("Passes", "Améliorer la coordination."),
        ("Tirs au panier", "Développer la précision."),
        ("Mini-match", "Appliquer les techniques.")
    ],
    "Handball": [
        ("Manipulation du ballon", "Maîtriser le ballon."),
        ("Passes et réception", "Améliorer la coordination."),
        ("Tirs au but", "Développer la précision."),
        ("Situation de jeu", "Appliquer les apprentissages.")
    ],
    "Volleyball": [
        ("Déplacements", "Améliorer la mobilité."),
        ("Manchette", "Contrôler le ballon."),
        ("Passe haute", "Améliorer la précision."),
        ("Jeu collectif", "Appliquer les techniques.")
    ],
    "Gymnastique": [
        ("Mobilisation articulaire", "Préparer le corps."),
        ("Équilibre", "Développer la stabilité."),
        ("Coordination", "Améliorer le contrôle moteur."),
        ("Enchaînement simple", "Appliquer les mouvements.")
    ]
}


def generate_lesson(sport, activity, age, level,
                    duration, students, objective, material):

    exercises = SPORTS.get(sport, SPORTS["Athlétisme"])

    # Répartition du temps
    accueil = 5
    echauffement = round(duration * 0.15)
    specifique = round(duration * 0.10)
    principal = round(duration * 0.50)
    calme = round(duration * 0.08)
    evaluation = duration - (
        accueil + echauffement + specifique +
        principal + calme
    )

    phases = [
        ("Accueil et présentation", accueil),
        ("Échauffement général", echauffement),
        ("Échauffement spécifique", specifique),
        ("Partie principale", principal),
        ("Retour au calme", calme),
        ("Évaluation et bilan", evaluation)
    ]

    result = f"""
# AIS SPORT
## FICHE PÉDAGOGIQUE

### 1. Informations générales

- **Discipline :** {sport}
- **Activité :** {activity}
- **Public :** {age}
- **Niveau :** {level}
- **Durée :** {duration} minutes
- **Effectif :** {students} élèves
- **Matériel :** {material}

### 2. Objectifs pédagogiques

- Développer les capacités motrices.
- Améliorer la coordination.
- Développer les capacités physiques.
- Respecter les règles de sécurité.
- **Objectif principal :** {objective}

### 3. Organisation temporelle

| Phase | Durée |
|---|---:|
"""

    for name, minutes in phases:
        result += f"| {name} | {minutes} min |\n"

    result += """
### 4. Exercices proposés

"""

    for i, (name, goal) in enumerate(exercises, 1):
        result += f"""
**Exercice {i} : {name}**

- Objectif : {goal}
- Organisation : travail en petits groupes.
- Consigne : réaliser l'exercice correctement.
- Répétitions : 2 à 3 fois selon le niveau.
- Récupération : adaptée à l'effort.
"""

    result += f"""
### 5. Organisation pédagogique

- Nombre d'élèves : {students}
- Groupes : répartition en petits groupes.
- Adapter les exercices à l'âge et au niveau.
- Prévoir un espace de travail sécurisé.

### 6. Évaluation

| Critères | Indicateurs |
|---|---|
| Technique | Exécution correcte |
| Coordination | Contrôle des mouvements |
| Participation | Engagement dans les exercices |
| Comportement | Respect des consignes |
| Progression | Amélioration individuelle |

Les résultats seront complétés après l'observation réelle.

### 7. Sécurité

- Vérifier le terrain et le matériel.
- Effectuer un échauffement progressif.
- Respecter les capacités des élèves.
- Prévoir des périodes de récupération.
- Arrêter l'activité en cas de douleur ou de malaise.

### 8. Bilan pédagogique attendu

Amélioration des capacités motrices, apprentissage
des techniques sportives et développement de
l'esprit collectif.
"""

    return result


def save_file(content):
    file = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".txt",
        prefix="AIS_",
        delete=False,
        encoding="utf-8"
    )
    file.write(content)
    file.close()
    return file.name


def prepare(sport, activity, age, level,
            duration, students, objective, material):

    if students < 1 or duration < 20:
        return "Veuillez vérifier la durée et l'effectif.", None

    content = generate_lesson(
        sport, activity, age, level,
        duration, students, objective, material
    )

    path = save_file(content)
    return content, path


# Assistant conversationnel initial
def chat(message, history):
    def extract_text(val):
        if isinstance(val, str):
            return val
        if isinstance(val, list):
            parts = []
            for item in val:
                if isinstance(item, dict) and "text" in item:
                    parts.append(str(item["text"]))
                elif hasattr(item, "text") and item.text:
                    parts.append(str(item.text))
                elif isinstance(item, str):
                    parts.append(item)
            return " ".join(parts) if parts else str(val)
        if isinstance(val, dict) and "text" in val:
            return str(val["text"])
        if hasattr(val, "text") and val.text:
            return str(val.text)
        return str(val)

    user_text = extract_text(message).strip()
    if not user_text:
        return history or [], ""

    msgs = []
    history_text = []
    for item in (history or []):
        if isinstance(item, gr.ChatMessage):
            role = str(item.role)
            text = extract_text(item.content)
            msgs.append(gr.ChatMessage(role=role, content=text))
            history_text.append(f"{role}: {text}")
        elif isinstance(item, dict) and "role" in item and "content" in item:
            role = str(item["role"])
            text = extract_text(item["content"])
            msgs.append(gr.ChatMessage(role=role, content=text))
            history_text.append(f"{role}: {text}")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        reply = "مفتاح GEMINI_API_KEY غير مضبوط في إعدادات Render."
    else:
        try:
            client = genai.Client(api_key=api_key)
            context_block = "\n".join(history_text[-6:])
            prompt = (
                "أنت مساعد بيداغوجي متخصص في التربية البدنية والرياضية (AIS Sport). "
                "أجب بدقة ووضوح وبأسلوب عملي ومختصر بنفس لغة المستخدم (العربية أو الفرنسية).\n\n"
                f"سياق المحادثة السابقة:\n{context_block}\n\n"
                f"السؤال الحالي: {user_text}"
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            reply = extract_text(response.text).strip() or "لم أتمكن من توليد رد واضح."
        except Exception as e:
            reply = f"تعذر الاتصال بـ Gemini: {str(e)}"

    msgs.append(gr.ChatMessage(role="user", content=user_text))
    msgs.append(gr.ChatMessage(role="assistant", content=reply))
    return msgs, ""
# ==================================
# INTERFACE GRAPHIQUE
# ==================================

with gr.Blocks(
    theme=gr.themes.Soft(),
    title="AIS - Assistant Intelligent Sport"
) as app:

    gr.Markdown("""
    # 🏃 AIS SPORT
    ### Assistant Intelligent Sport
    **Préparation • Organisation • Évaluation**
    """)

    with gr.Tabs():

        with gr.Tab("📋 Préparation des séances"):

            gr.Markdown("## Créer une fiche pédagogique")

            sport = gr.Dropdown(
                choices=list(SPORTS.keys()),
                value="Athlétisme",
                label="Discipline sportive"
            )

            activity = gr.Textbox(
                value="Course de vitesse",
                label="Type d'activité"
            )

            age = gr.Dropdown(
                ["6-11 ans", "12-15 ans", "15-18 ans",
                 "18 ans et plus"],
                value="12-15 ans",
                label="Âge des participants"
            )

            level = gr.Dropdown(
                ["Débutant", "Intermédiaire", "Avancé"],
                value="Débutant",
                label="Niveau"
            )

            duration = gr.Slider(
                20, 120, value=60, step=5,
                label="Durée (minutes)"
            )

            students = gr.Number(
                value=25,
                precision=0,
                label="Nombre d'élèves"
            )

            objective = gr.Textbox(
                value="Améliorer les capacités motrices",
                label="Objectif principal"
            )

            material = gr.Textbox(
                value="Plots, sifflet, chronomètre",
                label="Matériel disponible"
            )

            generate = gr.Button(
                "✨ Générer ma séance",
                variant="primary"
            )

            output = gr.Markdown(
                label="Fiche pédagogique"
            )

            download = gr.File(
                label="Télécharger la fiche"
            )

            generate.click(
                prepare,
                inputs=[
                    sport, activity, age, level,
                    duration, students, objective, material
                ],
                outputs=[output, download]
            )

        with gr.Tab("💬 Assistant conversationnel"):

            gr.Markdown("""
            ## Discutez avec AIS
            Posez vos questions sur l'EPS et le sport.
            """)

            chatbot = gr.Chatbot(height=400)

            message = gr.Textbox(
                placeholder="Écrivez votre question ici..."
            )

            send = gr.Button(
                "Envoyer",
                variant="primary"
            )

            send.click(
                chat,
                inputs=[message, chatbot],
                outputs=[chatbot]
            ).then(
                lambda: "",
                outputs=message
            )

            message.submit(
                chat,
                inputs=[message, chatbot],
                outputs=[chatbot]
            ).then(
                lambda: "",
                outputs=message
            )

    gr.Markdown("""
    ---
    **AIS SPORT | Assistant Intelligent Sport**
    Outil pédagogique pour l'éducation physique et sportive.
    """)


app.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 10000))
)
