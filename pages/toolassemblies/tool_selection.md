---
title: Tool selection
description: "Browse and search the FAIR Metroline tool catalogue and filter tools by domain, data life cycle phase and institute."
permalink: toolassemblies/tool_selection
toc: false
# Pages of tools that were removed from the list
redirect_from: [/cbioportal, /slide-score, /oncoanalyser]
---

{% capture intro %}Each tool page shows what the tool does, how it helps your data and who already uses it. Filter by FAIR principle, domain or phase, or search by name.<br><strong>Missing a tool?</strong> <a href="{{ '/contact' | relative_url }}?src=Tool%20catalogue#quick-suggestion">Suggest a tool</a> for the catalogue.{% endcapture %}
{% include page-intro.html lead="A selection of tools that help make your data FAIR and improve its quality." text=intro %}

{% include toolassemblies/search-tiles.html %}
