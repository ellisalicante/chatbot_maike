# **Maike - Socratic Chatbot Interface**

**Maike** is a hybrid application developed with **Angular** and
**Ionic**, integrated with **Firebase** and a local **FastAPI**
backend.
It provides the interface for an educational **Socratic chatbot**
designed at **ELLIS Alicante**, aimed at fostering critical thinking by
asking questions instead of giving direct answers.

This project was developed as part of a **Master's Thesis (TFM)** in
Mobile Software Development at the **University of Alicante**.

------------------------------------------------------------------------

## ✨ **Features**

-   🔐 **Secure login** with Firebase Authentication (email/password &
    Google).
-   📝 **Essay management**: create, edit, version, and delete essays.
-   🧩 **Automatic argument analysis**: segmentation into claims and
    premises, quality assessment (strong/weak).
-   💬 **Socratic chat**: dialogue with the assistant, generating
    critical questions to improve writing.
-   📜 **Version history** with copy-to-clipboard support.
-   🎙 **Voice mode**: speech-to-text input and text-to-speech responses
    using Capacitor plugins or Web Speech API.
-   📱 **Hybrid & responsive design**: optimized for desktop (split-pane
    layout) and mobile (tab-based navigation).
-   ♿ **Accessibility-first approach**: keyboard navigation, ARIA
    labels, high contrast, and screen reader support.
-   🌗 **Light/Dark themes** with user-controlled theme switcher.

------------------------------------------------------------------------

## 📂 **Project Structure**

    chatbotApp/
    ├── src/
    │   ├── app/
    │   │   ├── components/   # chat-content, essay-editor, essay-analysis, essay-input, version-history-modal
    │   │   ├── pages/        # login, chat
    │   │   ├── services/     # auth, firestore, config, model-api, theme
    │   │   ├── guards/       # auth.guard.ts
    │   │   ├── interfaces/   # TS types for essays, messages, versions, user profiles
    │   │   ├── utils/        # ai-payload-util.ts
    │   ├── assets/           # images, icons, model configs
    │   ├── theme/            # SCSS variables (colors, typography)
    │   └── environments/     # environment configs
    │
    ├── AM_SQ/                # AI model (Python)
    │   ├── launch_main.py
    │   └── api.py            # FastAPI endpoints

------------------------------------------------------------------------

## 🚀 **Installation & Setup**

### **Requirements**

-   Node.js (with npm)
-   Ionic CLI → `npm i -g @ionic/cli`
-   Python 3 (for the local API)
-   Android Studio (SDK, JDK 21) or Xcode (for mobile builds)

### **Steps**

1.  **Clone the repository**

```bash
git clone <your-repo-url>.git
cd <your-project-folder>
```


2.  **Install dependencies**

``` bash
npm install
```

3.  **Run in browser**

``` bash
ionic serve
```

Opens at **http://localhost:8100**.

4.  **Start the local API**

``` bash
cd AM_SQ
pip install -r requirements.txt
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

5.  **Run on Android/iOS**

``` bash
ionic capacitor add android   # or ios
ionic build --configuration=development
ionic capacitor sync android  # or ios
ionic capacitor run android -l --external --configuration=development
```

------------------------------------------------------------------------

## 👩‍💻 **Authors & Contributors**

-   **Marta Serrador Vilanova** - Master's Thesis, University of
    Alicante (2025)\
-   **Lucile Favero** - Lead researcher at ELLIS Alicante, core
    developer of the Socratic chatbot model\
-   **Juan Antonio Pérez Ortiz** - Thesis supervisor, University of
    Alicante

*Project carried out in collaboration with **ELLIS Alicante**.*
