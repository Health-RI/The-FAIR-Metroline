---
title: Make existing patient data machine-actionable using a semantic model
permalink: use-cases/make_data_machine_actionable
redirect_from: /scenarios/make_data_machine_actionable
page_id: make_data_machine_actionable
custom_js: metro-timeline
---

## Use Case Overview
Research data may already have clearly defined data elements and standardised values, but this does not necessarily mean that computer systems can interpret their meaning and relationships consistently. For example, even when a codebook uses ontology terms to define values, additional work may be needed to represent how those values relate to patients or other entities.

By reusing existing semantic models and ontologies, you can represent these relationships in a machine-readable format, such as the Resource Description Framework (RDF). This makes it easier for software to interpret, query and combine data from different sources.

<div class="metro-examples">
  <h4>Example: Researcher</h4>
  <div class="example-content">
    <div class="example-panel active" data-example="1">
      <p>I am working with patient data collected through an electronic data capture (EDC) system. My codebook already defines a variable called phenotypic_sex, with values linked to terms from the <a href="https://obofoundry.org/ontology/pato.html">Phenotype and Trait Ontology (PATO)</a>. I want to create a semantic model that describes how these values relate to individual patients and use it to generate RDF from my data.</p>
    </div>
  </div>
</div>

{% include use-case-overview.html
  complexity="High"
  experts="Semantic expert, Data steward, Technical specialist, supported by a Researcher with domain knowledge"
  outcome="Patient data represented in RDF using a semantic model and standardised ontology terms"
  complexity_tooltip="Semantic modelling is a specialist discipline that is hard to get right, even for experienced practitioners: seemingly small modelling choices can have unintended consequences. Reusing existing models and ontologies, with the help of a semantic expert, keeps the effort manageable."
  experts_tooltip="The semantic expert selects suitable models, ontology terms and relationships and designs the RDF pattern. The data steward makes sure the codebook, mappings and modelling decisions are documented and that access conditions are respected. The technical specialist configures the transformation software and the storage of the generated RDF. The researcher confirms that the model reflects the intended meaning of the data."
  outcome_tooltip="Your patient data are represented in RDF following a documented semantic model, with ontology terms that make their meaning and relationships explicit. Software can now interpret, query and combine the data with other sources, and the same pattern and mappings can be reused to transform new records."
%}

{% assign journey_stops = site.data.use-cases.make_data_machine_actionable | where_exp: "item", "item.status != 'prerequisite'" %}
{% assign prerequisites = site.data.use-cases.make_data_machine_actionable | where_exp: "item", "item.status == 'prerequisite'" %}

{% if prerequisites.size > 0 %}
{% include use-case-prerequisites.html prerequisites=prerequisites %}
{% endif %}

## Your Journey

{% include timeline.html stops=journey_stops %}
