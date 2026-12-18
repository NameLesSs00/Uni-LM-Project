# Deployment & Automation Guide — AutoWorth AI

This guide documents the full end-to-end Docker workflow for **AutoWorth AI**: how the container is defined, why GitHub Actions and Secrets are used to build and push to Docker Hub, and how to deploy the published image on **AWS Lightsail** (or any Docker host).

---

## 1. Why This Architecture Exists

| Component | File / Service | Why We Use It |
| --- | --- | --- |
| **Container Definition** | [Dockerfile](Dockerfile) | Packages `app.py`, `car_recommendation.py`, the frozen XGBoost model (`models/`), cleaned datasets (`data/`), and evaluation results (`results/`) with slim runtime dependencies (`requirements-runtime.txt`). |
| **Local Runner** | [docker-compose.yml](docker-compose.yml) | Lets anyone with Docker installed run the app locally on port `8501` with a single command (`docker compose up --build -d`). |
| **Cloud Builder** | [`.github/workflows/docker-publish.yml`](.github/workflows/docker-publish.yml) | Builds the Docker image on GitHub's Ubuntu servers instead of your local machine (uses **0 MB** of local disk space and requires no local Docker Desktop). |
| **Encrypted Credentials** | GitHub Actions Secrets | Stores `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` securely on GitHub so credentials are never committed to the repository. |
| **Image Registry** | Docker Hub (`nameless0101/uni-project-cars-ml`) | Stores the built container image (`:v1` and `:latest`) so cloud hosts can pull and run it anywhere. |
| **Cloud Hosting** | AWS Lightsail Container Service | Pulls the Docker Hub image and serves the Streamlit app over a public HTTPS URL. |

---

## 2. Local Docker Execution (For Machines With Docker)

Run locally on port `8501` using Docker Compose:
```bash
docker compose up --build -d
```

Or pull and run the published Docker Hub image directly without cloning or building:
```bash
docker run -d --name autoworth-ai -p 8501:8501 nameless0101/uni-project-cars-ml:v1
```
Access the app at `http://localhost:8501`.

---

## 3. Automated Build & Push (GitHub Actions → Docker Hub)

### Repository & Secrets Setup
1. **GitHub Repository:** `NameLesSs00/Uni-LM-Project` (branch `main`)
2. **Docker Hub Repository:** `nameless0101/uni-project-cars-ml` (set to **Public** so AWS Lightsail can pull it without extra registry credentials)
3. **GitHub Secrets** (`Settings → Secrets and variables → Actions`):
   - `DOCKERHUB_USERNAME`: `nameless0101`
   - `DOCKERHUB_TOKEN`: Docker Hub Personal Access Token with **Read & Write** (or **Read, Write, Delete**) permissions — *Read-only tokens fail with `401 Unauthorized` on push.*

### How the Workflow Runs
[`.github/workflows/docker-publish.yml`](.github/workflows/docker-publish.yml) triggers automatically on every push to `main` or `master` (or manually via **Actions → Build and Push Docker Image → Run workflow**). It builds `./Dockerfile` and pushes:
- `nameless0101/uni-project-cars-ml:latest`
- `nameless0101/uni-project-cars-ml:v1`

---

## 4. Deploying on AWS Lightsail Container Service

Docker Hub stores your image; **AWS Lightsail** runs it online.

1. Open **AWS Console → Lightsail → Containers → Create container service**.
2. **Capacity:** Choose **Micro (1 GB RAM, 0.25 vCPU)** or **Small (2 GB RAM, 0.5 vCPU)** *(2 GB recommended for XGBoost, Pandas, and Matplotlib)*.
3. **Container Configuration:**
   - **Container name:** `autoworth-ai`
   - **Image:** `nameless0101/uni-project-cars-ml:v1`
   - **Launch command:** leave blank (uses the `CMD` in [Dockerfile](Dockerfile))
   - **Environment variables:**
     - `STREAMLIT_SERVER_HEADLESS` = `true`
     - `STREAMLIT_BROWSER_GATHER_USAGE_STATS` = `false`
   - **Open ports:** `8501` (`HTTP`)
4. **Public Endpoint:**
   - Select container **`autoworth-ai`** and port **`8501`**.
   - Under **Customize health check**, set **Path** to `/_stcore/health`.
5. Click **Save and deploy**. Once the status changes to **Running**, open the public `https://...` URL shown at the top of the Lightsail service page.

---

## 5. Updating the Live App

Whenever you modify code (such as `app.py` or `car_recommendation.py`):
1. Commit and push your changes to `main` on GitHub:
   ```bash
   git add .
   git commit -m "Describe your change"
   git push origin main
   ```
2. Wait for the **Build and Push Docker Image** workflow in GitHub **Actions** to finish pushing the updated image to Docker Hub.
3. In **AWS Lightsail**, open your container service → **Deployments** → **Modify your deployment** → **Save and deploy** to pull and run the newly pushed image.

---

## 6. Alternative Hosting Options

- **Amazon EC2:** Launch an Ubuntu instance (`t3.small` or Free Tier `t2.micro`/`t3.micro`), open port `8501` (or `80`) in the Security Group, install `docker.io`, and run:
  ```bash
  sudo docker run -d --name autoworth-ai --restart unless-stopped -p 8501:8501 nameless0101/uni-project-cars-ml:v1
  ```
- **Amazon ECS (Fargate):** Create a task definition with image `docker.io/nameless0101/uni-project-cars-ml:v1`, container port `8501`, and health check `/_stcore/health`.
- **Streamlit Community Cloud (No Docker):** Connect `NameLesSs00/Uni-LM-Project` (`main`, `app.py`) at [share.streamlit.io](https://share.streamlit.io/).
