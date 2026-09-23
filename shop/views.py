from django.shortcuts import render
from django.http import HttpResponse
from django.views.generic.edit import CreateView

from .models import Product, Purchase

# Create your views here.
def index(request):
    products = Product.objects.all()
    context = {'products': products}
    return render(request, 'shop/index.html', context)


class PurchaseCreate(CreateView):
    model = Purchase
    fields = ['product', 'person', 'address', 'birth_date']

    def form_valid(self, form):
        self.object = form.save(commit=False)

        self.object.price = self.object.calculate_price()

        self.object.save()

        if self.object.price < self.object.product.price:
            return HttpResponse(
                f'Спасибо за покупку, {self.object.person}! '
                f'Вам предоставлена скидка 10%. '
                f'Цена товара: {self.object.price} руб.'
            )

        return HttpResponse(
            f'Спасибо за покупку, {self.object.person}! '
            f'Цена товара: {self.object.price} руб.'
        )

