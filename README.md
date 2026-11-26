# The Drinks Business – RSS feed for Feedly

thedrinksbusiness.com no longer publishes RSS. This repository rebuilds a feed once a day (21:17 UTC, 18:17 in São Paulo)
from the site's public WordPress post list and publishes it on GitHub Pages, so Feedly can follow it.

- `make_feed.py` – downloads the 50 latest posts and writes `docs/feed.xml` (title, link, date, author, category, excerpt).
- `.github/workflows/update-feed.yml` – runs the script daily and commits the feed only when there are new articles.

## Setup (one time, about 10 minutes)

You need a free GitHub account. Replace `YOURNAME` below with your GitHub username.

### 1. Create the repository

1. Go to https://github.com/new
2. Repository name: `tdb-rss`
3. Choose **Public** (GitHub Pages is free only for public repositories).
4. Leave "Add a README" unchecked. Click **Create repository**.

### 2. Upload the files from your Mac

Unzip `tdb-rss.zip` into your home folder, then in Terminal:

```bash
cd ~/tdb-rss
git init
git add .
git commit -m "Initial feed setup"
git branch -M main
git remote add origin https://github.com/YOURNAME/tdb-rss.git
git push -u origin main
```

If Git asks for a password, use a personal access token rather than your account password
(https://github.com/settings/tokens → "Generate new token (classic)" → tick `repo` and `workflow`).
Alternatively install the GitHub CLI (`brew install gh`, then `gh auth login`) and push again.

No Terminal? On the empty repository page click **uploading an existing file** and drag in the
contents of the folder. In Finder press Cmd+Shift+. first so the hidden `.github` folder is visible
and included.

### 3. Allow the workflow to save the feed

Repository → **Settings → Actions → General → Workflow permissions** → select
**Read and write permissions** → **Save**.

### 4. Turn on GitHub Pages

Repository → **Settings → Pages** → Source: **Deploy from a branch** → Branch: `main`, folder: `/docs` → **Save**.
After a minute or two the feed is live at:

```
https://YOURNAME.github.io/tdb-rss/feed.xml
```

### 5. Run it once by hand

Repository → **Actions** tab → **Update feed** → **Run workflow**. A green tick means it worked.
From then on it runs once a day automatically. To change the time, edit the `cron` line in `.github/workflows/update-feed.yml` (times are UTC; São Paulo is UTC−3).

### 6. Add to Feedly

Feedly → **Follow sources** → paste `https://YOURNAME.github.io/tdb-rss/feed.xml` → Follow.
Put it in a folder such as "Trade news" together with `https://www.meininger.de/en/rss.xml`,
and set that folder's layout to **Title-only**.

## Running it locally (optional)

```bash
cd ~/tdb-rss
python3 make_feed.py
open docs/feed.xml
```

Only Python 3 and `curl` are needed (both ship with macOS); no packages to install.

## If it stops working

- **Actions tab shows red crosses with "403"**: the site's Cloudflare protection is blocking GitHub's
  servers. The previous feed stays in place, so nothing breaks in Feedly; it just stops updating.
  Fallback: run `python3 make_feed.py` on your Mac on a schedule and push, or switch to RSS.app.
- **"This scheduled workflow is disabled"**: GitHub pauses scheduled jobs in repositories with no activity
  for 60 days. Click **Enable workflow** on the Actions tab.
- **Fewer or more items**: change `per_page=50` in `make_feed.py` (maximum 100).
