from django import forms
from django.forms import inlineformset_factory
from .models import Product, Sale, SaleItem


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class SaleForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Sale
        fields = ["customer_name", "amount_paid"]


class SaleItemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ["product", "quantity", "selling_price"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.filter(stock__gt=0)
        self.fields["selling_price"].widget.attrs["placeholder"] = "Product price"
        self.fields["product"].queryset = Product.objects.filter(stock__gt=0, is_active=True)


SaleItemFormSet = inlineformset_factory(
    Sale,
    SaleItem,
    form=SaleItemForm,
    extra=4,
    min_num=1,
    validate_min=True,
    can_delete=False,
)
from .models import Product, Sale, SaleItem   # make sure Product is imported


class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "image", "buying_price", "selling_price", "stock", "low_stock_limit"]