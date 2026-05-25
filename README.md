.
          ███    ███   █████    ██████   ██   █████   █████   █████   █████   █████    █████  ██   ██
          ████  ████  ██   ██  ██        ██  ██      ██       ██     ██   ██  ██  ██  ██      ██   ██
          ██ ████ ██  ███████  ██   ███  ██  ██       █████   █████  ███████  █████   ██      ███████
          ██  ██  ██  ██   ██  ██    ██  ██  ██           ██  ██     ██   ██  ██  ██  ██      ██   ██
          ██      ██  ██   ██   ██████   ██   █████   █████   █████  ██   ██  ██   ██  █████  ██   ██



              .
                             /^\     .
                        /\   "V"
                       /__\   I      O  o
                      //..\\  I     .
                      \].`[/  I
                      /l\/j\  (]    .  O
                     /. ~~ ,\/I          .
                     \\L__j^\/I       o
                      \/--v}  I     o   .
                      |    |  I   _________
                      |    |  I c(`       ')o
                      |    l  I   \.     ,/      
                    _/j  L l\_!  _//^---^\\_
                 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

# Magic Project – Semantic Search & Management API (Onyxia / FastAPI)

This project allows you to launch a **FastAPI backend** and a simple **web front-end** to explore and search *Magic: The Gathering* cards semantically, using text embeddings generated via the **Ollama API** on SSP Cloud.  

Everything runs entirely within **Onyxia**, using a VSCode Python service, a PostgreSQL service, and external data files.

---

## Step 1 — Launch Onyxia Services

### 1. Start the VSCode Python Service
- Create a **VSCode Python** service on Onyxia.  
> ⚠️ Expose port **9876**.  
- Verify that the working directory is set to:
  ```
  /home/onyxia/work
  ```

### 2. Start the PostgreSQL Service
- Create a **PostgreSQL** service on Onyxia.  
- Save the connection details shown in the service README:
  - `Hostname`
  - `Password`

These details will be used later in the `.env` file.

---

## Step 2 — Download Required Data Files

You need **4 main data files** before running the project.

### 1. Embeddings Description
 [Download here](https://minio.lab.sspcloud.fr/gregouz/Embeddings_description.csv?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Content-Sha256=UNSIGNED-PAYLOAD&X-Amz-Credential=EXHAW2IEBSUSSDN5SGJS%2F20251121%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Date=20251121T220144Z&X-Amz-Expires=604800&X-Amz-Security-Token=eyJhbGciOiJIUzUxMiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3NLZXkiOiJFWEhBVzJJRUJTVVNTRE41U0dKUyIsImFsbG93ZWQtb3JpZ2lucyI6WyIqIl0sImF1ZCI6WyJtaW5pby1kYXRhbm9kZSIsIm9ueXhpYSIsImFjY291bnQiXSwiYXV0aF90aW1lIjoxNzYzMzE1NjUzLCJhenAiOiJvbnl4aWEiLCJlbWFpbCI6ImdyZWdvaXJlLmZlcnRvbkBlbGV2ZS5lbnNhaS5mciIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJleHAiOjE3NjQzNDg0NTAsImZhbWlseV9uYW1lIjoiRmVydG9uIiwiZ2l2ZW5fbmFtZSI6IkdyZWdvaXJlIiwiZ3JvdXBzIjpbIlVTRVJfT05ZWElBIl0sImlhdCI6MTc2Mzc0MzY1MCwiaXNzIjoiaHR0cHM6Ly9hdXRoLmxhYi5zc3BjbG91ZC5mci9hdXRoL3JlYWxtcy9zc3BjbG91ZCIsImp0aSI6Im9ucnRydDoxNDFjNjBiZS1hYzRhLWQwYTEtNmZhOS02MmU3ZGU2MTFmZmMiLCJuYW1lIjoiR3JlZ29pcmUgRmVydG9uIiwicG9saWN5Ijoic3Rzb25seSIsInByZWZlcnJlZF91c2VybmFtZSI6ImdyZWdvdXoiLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiIsImRlZmF1bHQtcm9sZXMtc3NwY2xvdWQiXX0sInJlc291cmNlX2FjY2VzcyI6eyJhY2NvdW50Ijp7InJvbGVzIjpbIm1hbmFnZS1hY2NvdW50IiwibWFuYWdlLWFjY291bnQtbGlua3MiLCJ2aWV3LXByb2ZpbGUiXX19LCJyb2xlcyI6WyJvZmZsaW5lX2FjY2VzcyIsInVtYV9hdXRob3JpemF0aW9uIiwiZGVmYXVsdC1yb2xlcy1zc3BjbG91ZCJdLCJzY29wZSI6Im9wZW5pZCBwcm9maWxlIGdyb3VwcyBlbWFpbCIsInNpZCI6ImYzZDlkZmMzLWMzZmYtNGQ1MS04MmY2LThmYjI4YTU1N2I3ZCIsInN1YiI6IjM4Y2ZjZDU2LTVlYTItNDE2My1iZWY1LTJjMWJlMjAxOTZhYSIsInR5cCI6IkJlYXJlciJ9.A1SzjdZupeSD26YVQroOpPtT6GdIMk9SOJJZtm50xzsoVn9ptdTP9g-06o8-N4RXixfcF7ldpJFE2kev8dJw5w&X-Amz-Signature=5487b619b4f3f4c104774847920e5f617ccda7e131765fd3784bf2089a4aa752&X-Amz-SignedHeaders=host&x-amz-checksum-mode=ENABLED&x-id=GetObject)
 

### 2. Embeddings General
 [Download here](https://minio.lab.sspcloud.fr/gregouz/Embeddings_general.csv?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Content-Sha256=UNSIGNED-PAYLOAD&X-Amz-Credential=EXHAW2IEBSUSSDN5SGJS%2F20251121%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Date=20251121T220216Z&X-Amz-Expires=604800&X-Amz-Security-Token=eyJhbGciOiJIUzUxMiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3NLZXkiOiJFWEhBVzJJRUJTVVNTRE41U0dKUyIsImFsbG93ZWQtb3JpZ2lucyI6WyIqIl0sImF1ZCI6WyJtaW5pby1kYXRhbm9kZSIsIm9ueXhpYSIsImFjY291bnQiXSwiYXV0aF90aW1lIjoxNzYzMzE1NjUzLCJhenAiOiJvbnl4aWEiLCJlbWFpbCI6ImdyZWdvaXJlLmZlcnRvbkBlbGV2ZS5lbnNhaS5mciIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJleHAiOjE3NjQzNDg0NTAsImZhbWlseV9uYW1lIjoiRmVydG9uIiwiZ2l2ZW5fbmFtZSI6IkdyZWdvaXJlIiwiZ3JvdXBzIjpbIlVTRVJfT05ZWElBIl0sImlhdCI6MTc2Mzc0MzY1MCwiaXNzIjoiaHR0cHM6Ly9hdXRoLmxhYi5zc3BjbG91ZC5mci9hdXRoL3JlYWxtcy9zc3BjbG91ZCIsImp0aSI6Im9ucnRydDoxNDFjNjBiZS1hYzRhLWQwYTEtNmZhOS02MmU3ZGU2MTFmZmMiLCJuYW1lIjoiR3JlZ29pcmUgRmVydG9uIiwicG9saWN5Ijoic3Rzb25seSIsInByZWZlcnJlZF91c2VybmFtZSI6ImdyZWdvdXoiLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiIsImRlZmF1bHQtcm9sZXMtc3NwY2xvdWQiXX0sInJlc291cmNlX2FjY2VzcyI6eyJhY2NvdW50Ijp7InJvbGVzIjpbIm1hbmFnZS1hY2NvdW50IiwibWFuYWdlLWFjY291bnQtbGlua3MiLCJ2aWV3LXByb2ZpbGUiXX19LCJyb2xlcyI6WyJvZmZsaW5lX2FjY2VzcyIsInVtYV9hdXRob3JpemF0aW9uIiwiZGVmYXVsdC1yb2xlcy1zc3BjbG91ZCJdLCJzY29wZSI6Im9wZW5pZCBwcm9maWxlIGdyb3VwcyBlbWFpbCIsInNpZCI6ImYzZDlkZmMzLWMzZmYtNGQ1MS04MmY2LThmYjI4YTU1N2I3ZCIsInN1YiI6IjM4Y2ZjZDU2LTVlYTItNDE2My1iZWY1LTJjMWJlMjAxOTZhYSIsInR5cCI6IkJlYXJlciJ9.A1SzjdZupeSD26YVQroOpPtT6GdIMk9SOJJZtm50xzsoVn9ptdTP9g-06o8-N4RXixfcF7ldpJFE2kev8dJw5w&X-Amz-Signature=35d3ae9781d1b9f673a23b7b986f17059c6e83656c5df432802308c9319af9f8&X-Amz-SignedHeaders=host&x-amz-checksum-mode=ENABLED&x-id=GetObject)

### 3. Card Images (from Scryfall)
- Visit [Scryfall Bulk Data](https://scryfall.com/docs/api/bulk-data)  
- Download **Default Cards**  
- Rename the downloaded file to:
  ```
  bdd_images.json
  ```

### 4. Card Database (from MTGJSON)
- Visit [MTGJSON Downloads](https://mtgjson.com/downloads/all-files/)  
- Download **AtomicCards.json**

---

## Step 3 — Upload the Files to Onyxia

1. Open the **Onyxia File Explorer → My Data**  
2. Upload the 4 files:  
   ```
   AtomicCards.json
   Embeddings_description.csv
   Embeddings_general.csv
   bdd_images.json
   ```

---

## Step 4 — Clone the Project
You can clone the project using one of two methods:

#### Option 1: Clone with Personal Access Token
In VSCode (open a terminal):

```bash
git clone https://{your_git_token}@github.com/GregLaGreg1/Projet_info_2A.git
cd Projet_info_2A
```

#### Option 2: Clone with GitHub Authentication 
- Open a terminal
```bash
git clone https://github.com/GregLaGreg1/Projet_info_2A.git
```
- When prompted, sign in using your GitHub credentials
```bash
cd Projet_info_2A
```
### Open the project in VScode
Then open the project folder in VSCode:  
**File → Open Folder → `/home/onyxia/work/Projet_info_2A`**

---

## 🗃️ Step 5 — Create the `data/` Folder and Add the Files
- Open a terminal
- At the project root:
```bash
mkdir -p data
```

Copy your uploaded files to the `data/` folder using:

```bash
mc cp s3/<user_name_on_onyxia>/AtomicCards.json data/
mc cp s3/<user_name_on_onyxia>/Embeddings_description.csv data/
mc cp s3/<user_name_on_onyxia>/Embeddings_general.csv data/
mc cp s3/<user_name_on_onyxia>/bdd_images.json data/
```

> ⚠️ Replace `<user_name_on_onyxia>` with your own Onyxia username.

---

## Step 6 — Create the `.env` File

At the project root, create a file named `.env` containing:

```env
POSTGRES_HOST=<your_postgres_host>
POSTGRES_PORT=5432
POSTGRES_DATABASE=defaultdb
POSTGRES_USER=postgres
POSTGRES_PASSWORD=<your_postgres_password>
POSTGRES_SCHEMA_TEST=mtg_test
```

> 💡 You can find these values in the README of your PostgreSQL Onyxia service.

---

## Step 7 — Set the PYTHONPATH

Still from the root directory, run:

```bash
export PYTHONPATH=$(pwd)
```

> This ensures that Python can find the project modules (`src.dao`, `src.service`, etc.).

---

## Step 8 — Install Dependencies

From the project root:

```bash
pip install -r requirements.txt
```

---

## Step 9 — Get Your Ollama API Token

1. Go to 👉 [https://llm.lab.sspcloud.fr](https://llm.lab.sspcloud.fr)  
2. Click your **profile icon → Account settings**  
3. Copy your **API key**
4. In your terminal, run:

```bash
export API_TOKEN=<your_ollama_api_key>
```
> ⚠️ Replace `<your_ollama_api_key>` with your own api key.

---

## 🧱 Step 10 — Initialize the Database Tables

Run the following command in your VSCode terminal:

```bash
python -m src.create_data.run_all
```

This will **automatically create all required tables** in your PostgreSQL database.  
The process takes several minutes — let it finish completely.

---

## Step 11 — Launch the FastAPI Server

Start the backend API on port **9876**:

```bash
uvicorn src.app:app --reload --host 0.0.0.0 --port 9876
```

A small VSCode pop-up will appear → click **“Open in Browser”**.

You’ll land on a **FastAPI home page **.  
Append `/docs` to the URL
You will now see the **Swagger UI** documentation, where you can test all API routes:
- `/search` → Semantic card search  
- `/formats` → Game format management  
- `/cards` → Card information and filters  

---

## Step 12 — Configure and launch the Front-End

Open a **new terminal** (⚠️ do NOT close the one running the API) and run:

```bash
cd frontend
```

Copy the URL of the API (ex : https://user-(...).user.lab.sspcloud.fr/proxy/9876)

```bash
export API_URL="<API_URL>"
```
> ⚠️ Replace `<API_URL>` with your API URL.

Run the following command in your VSCode terminal:
```bash
echo "const API_URL = \"${API_URL}\";" > jscript/config.js
```
> ⚠️ DON'T replace anything, copy as it is.

```bash
python -m http.server 8000
```
Another window will appear → click **“Open in Browser”**.  
This will display the HTML front-end of the application.

---

## Step 14 — Summary of Main Commands

| Action | Command |
|--------|----------|
| Clone repository | `git clone https://github.com/GregLaGreg1/Projet_info_2A.git` |
| Create `.env` file  | `touch .env` |
| Put readme info of postgres service in `.env` file |
| Create `data` folder | `mkdir -p data` |
| Copy files | `mc cp s3/<user>/... data/` |
| Create tables | `python -m src.create_data.run_all` |
| Export API key | `export API_TOKEN=<your_key>` |
| Install dependencies | `pip install -r requirements.txt` |
| Set Python path | `export PYTHONPATH=$(pwd)` |
| Run API | `uvicorn src.app:app --reload --host 0.0.0.0 --port 9876` |
| Run front-end | `python -m http.server 8000` |


## 👥 Using the Application – Roles & Permissions

After installing and launching the application (API + front-end), users can interact with the platform under three different roles. Each role offers a specific level of permission.

---

### 🟦 1. Guest (not logged in)

A **Guest** is anyone using the app without authentication.  
Guests have **read-only** access.

As a Guest, you can:
- Browse and **search cards** using semantic search  
- View **card details** (text, types, mana cost, etc.)  
- View **formats**  
- Access general information  

❗ Guests cannot modify any data.

---

### 🟩 2. Player (registered user)

A **Player** is a standard authenticated user.

A Player can:
- Do everything a Guest can  
- **Create decks**  
- **Add cards** to their decks  
- **Remove cards** from a deck  
- Manage **favorite cards** (add/remove from favorites)

Players can manage their own resources but **cannot modify global data** such as formats or card definitions.

---

### 🟥 3. Admin (administrator)

Admins are privileged users with full control over the platform.

An Admin can:
- Do everything a Player can  
- **Create, edit and delete cards**  
- **Create, edit and delete game formats**  
- Perform global **data maintenance** operations  
- **View application logs**  
- **List all registered users** (for monitoring / debugging)

Admins ensure consistency and integrity of the entire application.

---

## 🔐 Creating the First Admin Account

To create the **first Admin user**, you must run a dedicated initialization script.  
This step is required only once when the database is empty.

From the project root, run:

```bash
python -m src.create_initial_admin
```


## 📐 UML & Architecture Diagrams (Mermaid)

The project includes a full set of **UML diagrams**, stored in the folder:


These diagrams document the internal architecture of the backend, including:
- DAO (Data Access Objects)
- BO (Business Objects)
- Service Layer
- Deck & FavoriteCard workflow
- Sequence diagrams (API → service → DAO)
- Physical data model
- Activity diagrams
- Global class diagrams

### 📁 Diagram Categories

Here are the main files included:

- **Class Diagrams**
  - `class_diagram.md`
  - `Class_diagramBO.md`
  - `class_diagramDao.md`
  - `Class_diagrammService.md`
  - `class_diagramwithservice.md`

- **Activity Diagrams**
  - `Activity_DiagramDeckBuilder.md`
  - `Activity_Diagram_FavoriteCard.md`

- **Sequence Diagrams**
  - `sequence_diagrammDeck.md`
  - `sequence_diagrammMain.md`

- **Other Technical Docs**
  - `physical_data_model.md`
  - `flowchart.md`
  - Gantt planning (`diagramme_Gantt.html`, `.md`)
  - Use-case text file (`diagramme_cas_utilisation.txt`)

Each `.md` file contains a **Mermaid diagram block** describing a specific part of the application architecture.

---

## 🛠️ Visualizing Mermaid Diagrams in VS Code

To preview the diagrams directly in VS Code, install:

👉 **Markdown Preview Mermaid Support**  
(VS Code Marketplace)

### ▶️ How to preview  
Open any diagram markdown file, then:

- Press **Ctrl + Shift + V**  
**or**
- Right-click → **Open Preview**

VS Code will render the UML diagram visually, allowing you to explore:

- Relationships between classes  
- DAO ↔ Service ↔ BO structure  
- API call sequences  
- Data flows  
- Deck/Favorite workflows

This is extremely useful for understanding how the backend is structured and how each component interacts with the others.

---
You can now explore, build, and shape the Magic universe however you want… enjoy the journey, planeswalker!
