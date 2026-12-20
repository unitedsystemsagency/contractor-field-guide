# Publishing the field guide

The source lives on main. Edit editorial-data.txt, assets and build.py. Use Python 3.10 or later to run `python3 build.py` and `python3 validate.py`. Commit the generated Markdown, worksheets and site alongside the source. Keep customer data and credentials out of the repository.

In Settings → Pages, select GitHub Actions. A push to main or a manual run on main rebuilds and checks the guide before deploying only site/ to https://unitedsystemsagency.github.io/contractor-field-guide/. Confirm the deployment URL and open a chapter and guide while signed out. Review https://unitedsystemsagency.github.io/contractor-field-guide/sitemap.xml after deployment.

Only https://unitedsystemsagency.github.io/robots.txt controls crawlers for this host. The project copy under /contractor-field-guide/ documents the intended rule and sitemap. If the account site exists, add the sitemap line to its root robots.txt after checking existing policies. Submit the project sitemap separately in a verified search console.

Primary references are contextual and included on the relevant guides. On any legal, communications, reviews, or privacy guidance, recheck current official rules and get relevant advice for the business location and message type. Do not automate actions based on the examples alone. Follow the [Google AI search guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), [Google sitemap instructions](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), and the [GitHub Pages overview](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) if using Pages.

## City and trade editions

Each line in cities.txt contains the city and state, topic, trade key, introduction, local guidance, suggested action, example, source label and official URL. Separate fields with a vertical bar. Check the current source and jurisdiction whenever a rule changes. City names describe the examples and do not indicate service coverage.

Each line in trades.txt contains a key, trade, topic, introduction, intake questions, failure, action, measure and original playbook slug. Each block of ten rows follows the trade_groups order in build.py. Keep published keys stable. Review the source files together with the generated HTML before merging a change.
