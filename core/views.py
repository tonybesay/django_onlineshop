from django.shortcuts import render
from django.views.generic import TemplateView
from catalog.models import Category


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.all().order_by("name")[:12]
        return ctx

class ContactView(TemplateView):
    template_name = "core/contact.html"

class LegalView(TemplateView):
    template_name = "core/legal.html"