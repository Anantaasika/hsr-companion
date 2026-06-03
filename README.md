# Honkai: Star Rail (HSR) Companion Dashboard - Web Edition

A modern, high-fidelity static web application designed as a companion dashboard for Honkai: Star Rail. It is fully responsive, run entirely in the browser, and is optimized for hosting on **GitHub Pages**.

---

## 🚀 Live Demo & Deployment
You can access your dashboard online by deploying it directly to your GitHub account using GitHub Pages.

---

## 🛠️ Features

1. **Time Tracker**:
   - Live-updating countdowns for daily resets, weekly resets, and HSR patch releases.
   - Configurable server selection (`Asia (UTC+8)`, `America (UTC-5)`, `Europe (UTC+1)`) that instantly updates resets.
   - Computes and displays the three active end-game cycles (*Memory of Chaos*, *Pure Fiction*, *Apocalyptic Shadow*) with exact phase indicators and remaining times.

2. **Antigravity RNG Daily Explorer**:
   - Implements the XKCD Geohashing algorithm (Comic #426) in JavaScript using high-precision BigInt conversion to exactly align with Python's floating-point hex evaluation.
   - Computes daily coordinates and picks a stable farming zone from a predefined list of 33 HSR areas.
   - Date picker and base coordinate controls allow recalculating zones for any date and location.

3. **Interactive Map Hub**:
   - Quick-launch page to easily launch the official HoYoLAB Interactive Map or the AppSample community map in a clean new tab (bypassing `X-Frame-Options` embedding blocks).

4. **Resource Planner**:
   - Fully interactive character leveling, ascension, and trace calculator.
   - Computes precise material quantities (EXP Guides, stagnant shadow boss drops, credits, and traces).
   - Generates exact Trailblaze Power (stamina) farming budgets and lists natural regeneration days required.

---

## 💻 Running Locally

You do not need a server or compiling setup. Simply:
1. Open the project folder.
2. Double-click the `index.html` file to open it directly in Google Chrome, Safari, Firefox, or Edge.

---

## 📤 Step-by-Step GitHub Pages Deployment

Follow these commands in your terminal to initialize git, push your files to GitHub, and deploy your site online:

### Step 1: Initialize Git and Commit Files
Open your terminal in `/Users/iputuanantasika/anti-gravity-project` and run:
```bash
# Initialize a local Git repository
git init -b main

# Stage all files (index.html, styles.css, app.js, README.md)
git add .

# Create the initial commit
git commit -m "Initial commit of HSR Companion Dashboard Web version"
```

### Step 2: Create a Repository on GitHub
1. Open your web browser and go to [GitHub](https://github.com/) (log in or sign up).
2. Click the **`+`** icon in the top-right corner and select **New repository**.
3. Name your repository: `hsr-companion`.
4. Leave it as **Public** (required for free GitHub Pages).
5. Do **NOT** initialize the repository with a README, `.gitignore`, or license.
6. Click **Create repository**.

### Step 3: Link Local Repository and Push to GitHub
Copy the commands under *"…or push an existing repository from the command line"* from your new GitHub repository page, or run:
```bash
# Link your local folder to your remote GitHub repository
# Replace <your-github-username> with your actual GitHub username!
git remote add origin https://github.com/<your-github-username>/hsr-companion.git

# Push your code to the remote repository
git push -u origin main
```

### Step 4: Enable GitHub Pages
1. Go to your repository page on GitHub (`https://github.com/<your-github-username>/hsr-companion`).
2. Click on the **Settings** tab (the gear icon at the top).
3. In the left-hand sidebar, scroll down to the *Code and automation* section and click **Pages**.
4. Under *Build and deployment* -> *Source*, ensure **Deploy from a branch** is selected.
5. Under *Branch*, click the dropdown (currently showing *None*) and select **`main`**.
6. Leave the folder as `/ (root)` and click **Save**.

### Step 5: View Your Live App!
GitHub will now build and deploy your site. This takes about 1-2 minutes:
- Refresh the Pages tab. At the top of the page, you will see a box showing: 
  *`"Your site is live at https://<your-username>.github.io/hsr-companion/"`*
- Click that link to open your HSR Companion Dashboard online from any device!
# hsr-companion
