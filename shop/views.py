from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.views import LoginView
from django.views.generic.edit import CreateView

from .forms import RegisterUserForm, LoginUserForm
from .models import Product, Purchase

# Create your views here.
def index(request):
    products = Product.objects.all()
    context = {'products': products}
    return render(request, 'shop/index.html', context)


class PurchaseCreate(CreateView):
    model = Purchase
    fields = ['product', 'person', 'address', 'birth_date']

    def get_initial(self):
        initial = super().get_initial()

        if self.request.user.is_authenticated:
            initial['person'] = self.request.user.username

        return initial

    def form_valid(self, form):
        self.object = form.save(commit=False)

        self.object.price = self.object.calculate_price()

        self.object.save()

        return render(
            self.request,
            'shop/purchase_success.html',
            {
                'person': self.object.person,
                'price': self.object.price,
                'discounted': self.object.price < self.object.product.price,
            }
        )


def register_user(request):
    if request.method == 'POST':
        form = RegisterUserForm(request.POST)

        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('index')
    else:
        form = RegisterUserForm()

    return render(request, 'shop/register.html', {'form': form})


class LoginUser(LoginView):
    form_class = LoginUserForm
    template_name = 'shop/login.html'


def logout_user(request):
    auth_logout(request)
    return redirect('index')

