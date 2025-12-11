from django.contrib import messages
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import SignUpForm

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("catalog:product_list")

    def form_valid(self, form):
        # Guardamos el nuevo usuario y hacemos login automático
        response = super().form_valid(form)
        user = self.object
        login(self.request, user)
        messages.success(self.request, "¡Registro completado! Bienvenido/a.")
        return response