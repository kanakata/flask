<x-admin.header></x-admin.header>
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1.5rem;flex-wrap:wrap;gap:1rem">
    <form method="GET" style="display:flex;gap:0.5rem">
        <input type="search" name="q" class="form-control" placeholder="Name or email…" style="width:260px">
        <button type="submit" class="btn btn-ghost btn-sm">Search</button>
    </form>
    <a href="/admin/pages/customers.php?export=csv" class="btn btn-outline btn-sm">Export CSV</a>
</div>

<div style="overflow-x:auto">
    <table class="data-table">
        <thead>
            <tr>
                {{-- <th><input type="checkbox" id="select-all"></th> --}}
                <th data-sort="name">Customer</th>
                <th data-sort="orders">Orders</th>
                <th data-sort="spent">Total Spent</th>
                <th data-sort="joined">Joined</th>
                {{-- <th>Status</th> --}}
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($customers as $c)

                    <tr>
                        {{-- <td><input type="checkbox" class="row-check" value=""></td> --}}
                        <td>
                            <div style="font-weight:500;color:var(--text)">{{  $c->name }}</div>
                            <div style="font-size:0.72rem;color:var(--text-muted)">{{ $c->email }}</div>
                        </td>
                        <td></td>
                        <td></td>
                        <td></td>
                        {{-- <td>
                            <span class="order-status">
                            </span>
                        </td> --}}
                        <td>
                            <a href="/admin/pages/customer-detail.php?id" class="btn btn-ghost btn-sm">View</a>
                        </td>
                    </tr>
            @endforeach
        </tbody>
    </table>
</div>
