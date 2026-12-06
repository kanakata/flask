<x-admin.header></x-admin.header>
<!-- Filters -->
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1.5rem;flex-wrap:wrap;gap:1rem">
    <form method="GET" style="display:flex;gap:0.5rem;flex-wrap:wrap">
        <input type="search" name="q" class="form-control" placeholder="Order ID or customer…" style="width:220px">
        <select name="status" class="form-control" style="width:150px">
            <option value="">All Statuses</option>
            <option>processing</option>
            <option>shipped</option>
            <option>delivered</option>
            <option>cancelled</option>
        </select>
        <input type="date" name="from" class="form-control" style="width:150px">
        <input type="date" name="to" class="form-control" style="width:150px">
        <button type="submit" class="btn btn-ghost btn-sm">Filter</button>
    </form>
    <a href="/admin/pages/orders.php?export=csv" class="btn btn-outline btn-sm">Export CSV</a>
</div>

<!-- Orders Table -->
<div style="overflow-x:auto">
    <table class="data-table">
        <thead>
            <tr>
                <th><input type="checkbox" id="select-all"></th>
                <th data-sort="id">Order ID</th>
                <th data-sort="customer">Customer</th>
                <th data-sort="date">Date</th>
                <th>Items</th>
                <th data-sort="total">Total</th>
                <th>Payment</th>
                {{-- <th>Status</th> --}}
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>

            @foreach ($orders as $o)
                <tr>
                    <td><input type="checkbox" class="row-check" value="{{  $o->product_order_id }}"></td>
                    <td style="font-weight:500;color:var(--text)">{{  $o->product_order_id }}</td>
                    <td>
                        <div>{{  $o->customer_name }}</div>
                        <div style="font-size:0.72rem;color:var(--text-muted)">{{  $o->customer_email }}</div>
                    </td>
                    <td>{{  $o->created_at }}</td>
                    <td>{{  $o->products_bought }}</td>
                    <td>{{  number_format($o->payment_amount) }}</td>
                    <td>{{  $o->payment_method }}</td>
                    {{-- <td><span class="order-status status-{{  $o['status'] }}">{{  ucfirst($o['status']) }}</span></td> --}}
                    <td>
                        <div style="display:flex;gap:0.4rem">
                            <a href="/admin/order-detail/{{ $o->product_order_id }}"
                                class="btn btn-ghost btn-sm">View</a>
                        </div>
                    </td>
                </tr>
            @endforeach

        </tbody>
    </table>
</div>

<div style="display:flex;justify-content:space-between;align-items:center;margin-top:1.5rem">
    <p style="font-size:0.8rem;color:var(--text-muted)">Showing {{  count($orders) }} orders</p>
    <nav class="pagination">
        <a href="#" class="page-btn active">1</a>
        <a href="#" class="page-btn">2</a>
        <a href="#" class="page-btn">›</a>
    </nav>
</div>

<x-admin.footer></x-admin.footer>
