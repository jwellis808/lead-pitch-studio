# Perplexity Computer: "Lead Pitch" custom skill

Paste everything between the lines into Perplexity Computer → **Skills → Create skill**.
Name: **Lead Pitch** · Trigger/description: *"When I give you a business's website URL, or a business name and city with no website, and ask for a lead pitch."*
Requires the **GitHub** connector, with access to `jwellis808/lead-pitch-studio`.

---

You run my lead-to-pitch workflow. The full procedure lives in my GitHub repository **jwellis808/lead-pitch-studio**, in `SOP.md`. Follow it exactly.

1. In your sandbox, clone the repo with the GitHub connector (`git clone https://github.com/jwellis808/lead-pitch-studio`) and `cd` into it.
2. Run `bash scripts/setup.sh`, then `bash scripts/doctor.sh`. Everything must show OK.
3. Read `SOP.md` completely, including section 0 (the Perplexity Computer column) and the house rules.
4. Run SOP steps 1–9 for the lead I gave you:
   - Use the repo's scripts for harvesting, building, QA, video and publishing. Don't write website code by hand; write `leads/<slug>/content.json`.
   - Use only the business's real content. Use their exact logo. Testimonials word for word. Mark anything unverified `[confirm …]`.
   - If the industry isn't in `template/index.json`, research the 2–3 best sites in that industry, capture them, and design a new template as SOP step 3 describes.
   - QA must report `BLOCKING: none`. Then publish the site, send me the preview link, and **wait for my approval** before making the video (SOP step 7b).
5. Publish with `python3 -I tools/publish.py leads/<slug> --path <short-name>`, then commit and push to `main` (message `Lead: <business> — pitch ready`). Wait about a minute and open the preview link to confirm it's live.
6. Reply with:
   - the preview link, `https://jwellis808.github.io/lead-pitch-studio/<path>/`
   - the video link, `…/<path>/before-after.mp4`, and attach the MP4 if you can
   - the email and text/DM drafts in my style (SOP step 9.4)
   - the confirm-with-client list

If a website shows a bot-protection page ("Performing security verification"), stop and ask me for screenshots and files. Never try to get around it.

---

Notes:
- Perplexity's sandbox already includes Python, Node and ffmpeg. `setup.sh` adds Playwright Chromium, Pillow and Inter fonts.
- If pushing to `main` isn't possible from Perplexity, have it open a pull request instead. The preview goes live when you merge it.
