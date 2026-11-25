<x-admin.header></x-admin.header>
@if (session("success"))
    <div class="alert alert-success">{{ session("success") }}</div>
@endif

@if (session("error"))
    <div class="alert alert-error">{{ session("error") }}</div>
@endif

@if ($errors->any())
    @foreach($errors->all() as $e)
        <div class="alert alert-error">{{ $e }}</div>
    @endforeach
@endif
<form method="POST" action="/admin/settings/general">
    @csrf
    {{-- General --}}
    <div class="checkout-section" style="width:100%;margin-bottom:1.5rem">
        <div class="checkout-section-title">General Settings</div>
        <div class="form-group">
            <label>Store Name</label>
            <input type="text" name="store_name" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Store Email</label>
            <input type="email" name="store_email" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Store Phone</label>
            <input type="text" name="store_phone" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Store Location</label>
            <input type="text" name="store_location" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Store Instagram</label>
            <input type="text" name="store_instagram" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Store Facebook</label>
            <input type="text" name="store_facebook" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Store Tiktok</label>
            <input type="text" name="store_tiktok" class="form-control" value="">
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>Currency</label>
                <select name="currency" class="form-control">
                    <option value="USD" selected>USD ($)</option>
                    <option value="KES">KES (KSh)</option>
                    <option value="EUR">EUR (€)</option>
                    <option value="GBP">GBP (£)</option>
                </select>
            </div>
            <div class="form-group">
                <label>Timezone</label>
                <select name="timezone" class="form-control">
                    <option value="Africa/Nairobi" selected>Africa/Nairobi (EAT)</option>
                    <option value="UTC">UTC</option>
                    <option value="Europe/London">Europe/London</option>
                </select>
            </div>
        </div>
        <button type="submit" class="btn btn-primary">Save Shop Settings</button>
    </div>

</form>

<form method="POST" action="/admin/settings/email">
    @csrf
    {{-- Email --}}
    <div class="checkout-section" style="width:100%;margin-bottom:1.5rem">
        <div class="checkout-section-title">Email / SMTP Settings</div>
        <div class="form-row">
            <div class="form-group">
                <label>SMTP Host</label>
                <input type="text" name="smtp_host" class="form-control" placeholder="smtp.mailtrap.io">
            </div>
            <div class="form-group">
                <label>SMTP Port</label>
                <input type="text" name="smtp_port" class="form-control" placeholder="587">
            </div>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>SMTP Username</label>
                <input type="text" name="smtp_username" class="form-control">
            </div>
            <div class="form-group">
                <label>SMTP Password</label>
                <input type="password" name="smtp_password" class="form-control">
            </div>
        </div>
        <button type="submit" class="btn btn-primary">Save Email Settings</button>
    </div>
</form>

<form method="POST" action="/admin/settings/announcement">
    @csrf
    {{-- announcement --}}
    <div class="checkout-section" style="width:100%;margin-bottom:1.5rem">
        <div class="checkout-section-title">Appearance</div>
        <div class="form-group">
            <label>Announcement Bar Text</label>
            <input type="text" name="announcement" class="form-control"
                value="Free shipping on orders over $150 | New arrivals every week">
        </div>
        <div class="form-group">
            <label>Announcement Bar Text</label>
            <input type="date" name="expiry" class="form-control"
                value="">
        </div>
        {{-- <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:1rem">
            <input type="checkbox" id="maintenance" name="maintenance" style="accent-color:var(--gold)">
            <label for="maintenance" style="font-size:0.85rem;cursor:pointer">Enable Maintenance Mode</label>
        </div> --}}
        <button type="submit" class="btn btn-primary">Save Announcement</button>
    </div>

</form>

<form method="POST" action="/admin/settings/shipping">
    @csrf
    {{-- Shipping --}}
    <div class="checkout-section" style="width:100%;margin-bottom:1.5rem">
        <div class="checkout-section-title">Add Shipment Location</div>

        <div class="form-group">
            <label>Shipment Location</label>
            <input type="text" name="shipment_location" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Shipping Courier</label>
            <input type="text" name="shipment_courier" class="form-control" value="">
        </div>
        <div class="form-group">
            <label>Shipping Cost</label>
            <input type="number" name="shipment_cost" class="form-control" value="">
        </div>
        {{-- <div class="form-group">
            <label>Express Shipping Cost ($)</label>
            <input type="number" name="express_shipping" class="form-control" value="19.99" step="0.01">
        </div> --}}
        <button type="submit" class="btn btn-primary">Add Location</button>
    </div>

</form>

<x-admin.footer></x-admin.footer>
