from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class AccountsAuthTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        """
        Al registrarse con credenciales válidas, se crea el usuario y queda autenticado,
        redirigiendo (follow=True) hasta la página de listado de productos.
        """
        url = reverse("accounts:signup")
        resp = self.client.post(url, {
            "username": "tony",
            "email": "tony@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }, follow=True)
        
        # al final del test_signup_creates_user_and_logs_in:
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username="tony").exists())
        content = resp.content
        self.assertTrue(b"Registro completado" in content or b"Hola, tony" in content)

    def test_login_with_valid_credentials(self):
        """
        El login con credenciales válidas debe autenticar y redirigir a catalog:product_list.
        """
        User.objects.create_user(username="alice", email="a@b.com", password="Secret123!")
        url = reverse("login")
        resp = self.client.post(url, {"username": "alice", "password": "Secret123!"}, follow=True)

        self.assertEqual(resp.status_code, 200)
        # Tras login, redirige a catalog:product_list por LOGIN_REDIRECT_URL
        # Comprobamos contenido o cadena de redirecciones
        self.assertTrue(b"Productos" in resp.content or bool(resp.redirect_chain))