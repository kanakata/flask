<?php
$adminTitle = 'Products';
$adminSection = 'products';
?>
<x-admin.header></x-admin.header>
{{-- Toolbar --}}
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1.5rem;flex-wrap:wrap;gap:1rem">
    <form method="GET" style="display:flex;gap:0.5rem">
        {{-- <input type="search" name="q" class="form-control" placeholder="Search products…" style="width:220px"
            value="">
        <select name="category" class="form-control" style="width:160px">
            <option value="">All Categories</option>
            <option>Outerwear</option>
            <option>Dresses</option>
            <option>Accessories</option>
            <option>Bottoms</option>
        </select> --}}
        {{-- <select name="status" class="form-control" style="width:130px">
            <option value="">All Status</option>
            <option>active</option>
            <option>draft</option>
        </select> --}}
        {{-- <button type="submit" class="btn btn-ghost btn-sm">Filter</button> --}}
    </form>
    <a href="/admin/product-form" class="btn btn-primary btn-sm">+ Add Product</a>

</div>

@if (session("success"))
    <div class="alert alert-success">{{ session("success") }}</div>
@endif

{{-- Table --}}
<div style="overflow-x:auto">
    <table class="data-table">
        <thead>
            <tr>
                {{-- <th><input type="checkbox" id="select-all"></th> --}}
                <th data-sort="name">Product</th>
                <th data-sort="category">Category</th>
                <th data-sort="price">Price</th>
                <th data-sort="stock">Stock</th>
                <th>Status</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($products as $product)
                <tr>
                    {{-- <td><input type="checkbox" class="row-check" value="{{  $product->product_id }}"></td> --}}
                    <td>
                        <div style="display:flex;align-items:center;gap:0.75rem">
                            <img src="{{  asset("storage/product-images/" . $product->product_image) }}"
                                alt="{{  asset("storage/product-images/" . $product->product_image) }}"
                                style="width:40px;height:50px;object-fit:cover;border-radius:2px;background:var(--surface-2)">
                            <div>
                                <div style="font-weight:500;color:var(--text)">{{ $product->product_name }}</div>
                                <div style="font-size:0.72rem;color:var(--text-muted)" class="product-id-holder"
                                    title="{{ $product->product_id }}">ID: {{ $product->product_id }}</div>
                                <script defer>
                                    document.addEventListener("DOMContentLoaded", () => {
                                        const product_id_holder = document.querySelectorAll(".product-id-holder");
                                        product_id_holder.forEach(id => {
                                            const content = id.textContent;
                                            id.textContent = `${content.substring(0, 10)}...`;
                                        });

                                    });
                                </script>
                            </div>
                        </div>
                    </td>
                    <td>{{ $product->product_category }}</td>
                    <td>{{ number_format($product->product_price) }}</td>
                    <td>
                        @if ($product->product_count == 0)
                            <span class="stock-badge stock-out">Out of Stock</span>
                        @elseif ($product->product_count <= 5)
                            <span class="stock-badge stock-low">{{ $product->product_count }} left</span>
                        @else
                            <span class="stock-badge stock-in">{{ $product->product_count }} in stock</span>
                        @endif
                    </td>
                    <td>
                        {{-- <span class="order-status">
                            {{ ucfirst(e($p['status'])) }}
                        </span> --}}
                    </td>
                    <td>
                        <div style="display:flex;gap:0.4rem">
                            <a href="/admin/product/edit/{{ $product->product_id }}" class="btn btn-ghost btn-sm">Edit</a>
                            <a href="/user/product/{{ $product->product_id }}" class="btn btn-ghost btn-sm"
                                target="_blank">View</a>
                            <a href="/admin/product/delete/{{ $product->product_id }}"
                                style="background: #c0392b; color: white;" class="btn btn-ghost btn-sm" target="_self">Del</a>
                            {{-- <button class="btn btn-danger btn-sm"
                                data-confirm="Delete '{{ $product->product_id }}'? This cannot be undone."
                                onclick="document.location='/admin/pages/product/delete/{{ $product->product_id }}'">Del</button>
                            --}}
                        </div>
                    </td>
                </tr>
            @endforeach
        </tbody>
    </table>
</div>

{{-- Pagination --}}
<div>
    <p style="font-size:0.8rem;color:var(--text-muted); padding-top: 20px;">Showing {{ count($products) }} of {{  count($products) }}
        products</p>
    <x-utils.pagination :totalPages="$total_pages" :currentPage="$current_page"></x-utils.pagination>
</div>

<x-admin.footer></x-admin.footer>
