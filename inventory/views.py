from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, DecimalField, F, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .form import ProductForm, SaleForm, SaleItemFormSet
from .models import Product, Sale, SaleItem


def revenue_expr():
    return Sum(F("quantity") * F("selling_price"), output_field=DecimalField())


def profit_expr():
    # Uses the cost stored on each sale item, not the product's current cost.
    return Sum(
        (F("selling_price") - F("buying_price")) * F("quantity"),
        output_field=DecimalField(),
    )


@login_required
def dashboard(request):
    today = timezone.localdate()
    items = SaleItem.objects.filter(
        sale__date__year=today.year,
        sale__date__month=today.month,
    )

    totals = items.aggregate(revenue=revenue_expr(), profit=profit_expr())

    sales_count = Sale.objects.filter(
        date__year=today.year,
        date__month=today.month,
    ).count()

    daily = list(
        items.annotate(day=TruncDate("sale__date"))
        .values("day")
        .annotate(
            revenue=revenue_expr(),
            profit=profit_expr(),
            counts=Count("sale", distinct=True),
        )
        .order_by("day")
    )

    by_product = list(
        items.values("product__name")
        .annotate(revenue=revenue_expr())
        .order_by("-revenue")[:5]
    )

    active_products = Product.objects.filter(is_active=True)
    stock_products = active_products.order_by("stock")[:8]

    chart_data = {
        "labels": [r["day"].strftime("%b %d") for r in daily],
        "revenue": [float(r["revenue"] or 0) for r in daily],
        "profit": [float(r["profit"] or 0) for r in daily],
        "counts": [r["counts"] for r in daily],
        "pie_labels": [r["product__name"] for r in by_product],
        "pie_values": [float(r["revenue"] or 0) for r in by_product],
        "stock_labels": [p.name for p in stock_products],
        "stock_values": [p.stock for p in stock_products],
    }

    context = {
        "month": today,
        "revenue": totals["revenue"] or 0,
        "profit": totals["profit"] or 0,
        "sales_count": sales_count,
        "products": active_products.order_by("name")[:6],
        "chart_data": chart_data,
    }
    return render(request, "dashboard.html", context)


@login_required
def low_stock(request):
    products = (
        Product.objects
        .filter(is_active=True, stock__lte=F("low_stock_limit"))
        .order_by("stock")
    )
    return render(request, "low_stock.html", {"products": products})


@login_required
def today_report(request):
    today = timezone.localdate()
    items = SaleItem.objects.filter(sale__date__date=today)

    totals = items.aggregate(revenue=revenue_expr(), profit=profit_expr())
    sales_count = Sale.objects.filter(date__date=today).count()

    context = {
        "today": today,
        "revenue": totals["revenue"] or 0,
        "profit": totals["profit"] or 0,
        "sales_count": sales_count,
    }
    return render(request, "today_report.html", context)


@login_required
def month_report(request):
    today = timezone.localdate()
    items = SaleItem.objects.filter(
        sale__date__year=today.year,
        sale__date__month=today.month,
    )

    totals = items.aggregate(revenue=revenue_expr(), profit=profit_expr())

    sales_count = Sale.objects.filter(
        date__year=today.year,
        date__month=today.month,
    ).count()

    daily = list(
        items.annotate(day=TruncDate("sale__date"))
        .values("day")
        .annotate(revenue=revenue_expr(), profit=profit_expr())
        .order_by("day")
    )

    chart_data = {
        "labels": [row["day"].strftime("%b %d") for row in daily],
        "revenue": [float(row["revenue"] or 0) for row in daily],
        "profit": [float(row["profit"] or 0) for row in daily],
    }

    context = {
        "month": today,
        "revenue": totals["revenue"] or 0,
        "profit": totals["profit"] or 0,
        "sales_count": sales_count,
        "daily": daily,
        "chart_data": chart_data,
    }
    return render(request, "month_report.html", context)


@login_required
def new_sale(request):
    if request.method == "POST":
        form = SaleForm(request.POST)
        formset = SaleItemFormSet(request.POST, instance=Sale())
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                sale = form.save()
                formset.instance = sale
                formset.save()
            messages.success(request, "Sale saved.")
            return redirect("sale_detail", pk=sale.pk)
    else:
        form = SaleForm()
        formset = SaleItemFormSet(instance=Sale())

    return render(request, "new_sale.html", {"form": form, "formset": formset})


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    return render(request, "sale_detail.html", {"sale": sale})


@login_required
def sale_list(request):
    sales = Sale.objects.order_by("-date").prefetch_related("items")[:50]
    return render(request, "sale_list.html", {"sales": sales})


@login_required
def product_list(request):
    q = request.GET.get("q", "").strip()
    products = Product.objects.order_by("name")
    if q:
        products = products.filter(name__icontains=q)
    return render(request, "product_list.html", {"products": products, "q": q})


@login_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Product added.")
            return redirect("product_list")
    else:
        form = ProductForm()
    return render(request, "product_form.html", {"form": form})


@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect("product_list")
    return render(request, "product_form.html", {"form": form, "product": product})


@login_required
@require_POST
def toggle_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save()
    state = "restored" if product.is_active else "hidden"
    messages.success(request, f"{product.name} {state}.")
    return redirect("product_list")