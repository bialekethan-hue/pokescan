# PokeScan (web app for iPhone)

Look up TCGplayer prices by name, number, or camera scan, and build a buy/sell offer.
Free. No Mac, no Apple developer account, no App Store. Setup is done in a web browser on your PC.

## Setup (about 20 minutes, once)

1. **Make a free GitHub account** at github.com.
2. **Create a repository:** click `+` (top right) > New repository. Name it `pokescan`, choose **Public**, click Create.
3. **Upload the files:** unzip this folder on your PC. On the new repo page click "uploading an existing file",
   then drag in the **contents** of this folder (the `web`, `backend` and `.github` folders, and README.md). Click Commit.
   - If the `.github` folder does not upload: click Add file > Create new file, type the name
     `.github/workflows/daily-sync.yml`, paste in the contents of that file from this folder, and commit.
4. **Optional, recommended:** get a free key at pokemontcg.io. In your repo go to Settings > Secrets and variables >
   Actions > New repository secret. Name: `POKEMONTCG_API_KEY`, value: your key.
5. **Build the price file:** open the repo's **Actions** tab. If asked, click the green button to enable workflows.
   Click `daily-sync` on the left, then **Run workflow**. Wait about 10 to 20 minutes for the green check.
   (If you see a permissions error: Settings > Actions > General > Workflow permissions > Read and write > Save, then run it again.)
6. **Turn on the website:** Settings > Pages > Source: "Deploy from a branch" > Branch: `gh-pages` / `(root)` > Save.
   After a minute your app is at `https://YOURUSERNAME.github.io/pokescan/`
7. **Put it on your iPhone:** open that address in **Safari**, tap Share > **Add to Home Screen**.

After this, prices update by themselves every night around 4 a.m. Eastern. The app re-checks each time you open it.
It also keeps the last prices saved on your phone, so it still works with poor signal at a show.

## Using it
- **Price tab:** type a name ("charizard"), name + number ("charizard 4"), or a number ("025/165").
  Results are sorted by price. Tap a price button to add that version of the card to your deal.
- **Scan:** tap Scan, fill the frame with the card, tap Read card. Tick "Japanese card" for Japanese cards.
- **Deal tab:** set quantity, edit any price, pick your offer % (60/70/75...). Shows what you offer. "Copy summary" for texting.

## Be aware
- Prices are TCGplayer **market** prices for near mint. Adjust for condition by editing the price in the Deal tab.
- Japanese cards usually have **no price** (TCGplayer barely sells them). You can add them and type a price yourself.
- Scanning reads the printed number and name from the camera. It is less accurate than Apple's built-in scanner. Use good light, no glare,
  no sleeve if possible. When it misses, Search is the fast fallback.
- Your deal list is saved on that phone only.
- The prices come through the free Pokémon TCG API (TCGplayer's own API is closed to new developers).
