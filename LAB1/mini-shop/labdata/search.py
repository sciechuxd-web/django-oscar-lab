"""SQLite-backed extension of Haystack's SimpleEngine for the lab.

SimpleEngine treats Oscar's mandatory visibility, structure and category
filters as text search terms. Preserve those filters as structured data
instead; no separate search service or index is needed.
"""
import json

from django.db.models import Min, Q
from haystack.backends.simple_backend import SimpleEngine, SimpleSearchBackend, SimpleSearchQuery
from haystack.models import SearchResult
from haystack.utils import get_model_ct_tuple
from oscar.core.loading import get_model


class LabSearchQuery(SimpleSearchQuery):
    def build_query(self):
        def encode(node):
            children = []
            for child in node.children:
                if hasattr(child, "children"):
                    children.append(encode(child))
                else:
                    name, value = child
                    if hasattr(value, "prepare"):
                        value = value.prepare(self)
                    children.append([name, value])
            return {"children": children, "connector": node.connector, "negated": node.negated}
        return json.dumps(encode(self.query_filter), default=str)


class LabSearchBackend(SimpleSearchBackend):
    def search(self, query_string, **kwargs):
        product = get_model("catalogue", "Product")

        def condition(name, value):
            if name == "is_public":
                return Q(is_public=str(value).lower() == "true")
            if name == "structure__in":
                return Q(structure__in=value)
            if name == "category__in":
                return Q(categories__pk__in=value)
            if name in ("content", "content__content", "text"):
                result = Q()
                for term in str(value).split():
                    result &= Q(title__icontains=term) | Q(description__icontains=term) | Q(upc__icontains=term)
                return result
            if name == "structure":
                return Q(structure=value)
            return Q(pk__in=[])

        def decode(node):
            result = Q()
            for child in node["children"]:
                part = decode(child) if isinstance(child, dict) else condition(*child)
                result = (result | part) if node["connector"] == "OR" else (result & part)
            return ~result if node["negated"] else result

        qs = product.objects.browsable()
        if query_string and query_string != "*":
            qs = qs.filter(decode(json.loads(query_string)))
        qs = qs.distinct()
        sort_map = {"title_exact": "title", "title_s": "title", "rating": "rating",
                    "date_created": "date_created", "price": "lab_price"}
        sort_fields = kwargs.get("sort_by") or []
        if any(field.lstrip("-") == "price" for field in sort_fields):
            qs = qs.annotate(lab_price=Min("stockrecords__price"))
        sort = [("-" if field.startswith("-") else "") + sort_map[field.lstrip("-")]
                for field in sort_fields if field.lstrip("-") in sort_map]
        if sort:
            qs = qs.order_by(*sort)
        results = []
        cls = kwargs.get("result_class") or SearchResult
        for obj in qs:
            app_label, model_name = get_model_ct_tuple(obj)
            hit = cls(app_label, model_name, obj.pk, 0)
            hit._model = obj.__class__
            hit._object = obj
            results.append(hit)
        return {"results": results, "hits": len(results)}


class LabSimpleEngine(SimpleEngine):
    backend = LabSearchBackend
    query = LabSearchQuery
