<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    @if (app()->environment("production"))
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link
            href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600&family=Jost:wght@300;400;500;600&display=swap"
            rel="stylesheet">
    @endif
    @vite(["resources/css/app.css"])
</head>

<body>

    <div class="auth-page">

        <div class="auth-visual">
            <div class="auth-visual-content">
                <a href="/" class="logo">Nyathi<span>.</span></a>
                <div style="margin-top:3rem">
                    {{-- <h2 style="color:#fff;margin-bottom:0.75rem">Join Nyathi today.</h2>
                    <p style="color:rgba(255,255,255,0.6)">Create your account and enjoy exclusive member benefits,
                        early access to sales, and a seamless shopping experience.</p> --}}
                </div>
            </div>
        </div>

        <div class="auth-panel">
            <div class="auth-logo">
                <a href="/" class="logo">Nyathi<span>.</span></a>
            </div>
            <h2 class="auth-title">Create Account</h2>
            <p class="auth-subtitle">Already have one? <a href="/admin/login" style="color:var(--gold)">Log in</a>
            </p>

            @if (session("info"))
                <div class="alert alert-info">{{ session("info") }}</div>
            @endif

            @if (session("error"))
                <div class="alert alert-error">{{ session("error") }}</div>
            @endif

            @if ($errors->any())

                @foreach($errors->all() as $e)
                    <div class="alert alert-error">{{ $e }}</div>
                @endforeach

            @endif

            <form method="POST" action="/admin/auth/register">
                <div class="form-row">
                    <div class="form-group">
                        <label for="first_name">First Name</label>
                        <input type="text" id="first_name" name="first_name" class="form-control" required
                            value="<?= e($_POST['first_name'] ?? '') ?>">
                    </div>
                    <div class="form-group">
                        <label for="last_name">Last Name</label>
                        <input type="text" id="last_name" name="last_name" class="form-control" required
                            value="<?= e($_POST['last_name'] ?? '') ?>">
                    </div>
                </div>

                <div class="form-group">
                    <label for="email">Email Address</label>
                    <input type="email" id="email" name="email" class="form-control" autocomplete="email" required
                        value="<?= e($_POST['email'] ?? '') ?>">
                </div>

                <div class="form-group">
                    <label for="password">Password</label>
                    <div style="position:relative">
                        <input type="password" id="password" name="password" class="form-control" minlength="8"
                            required>
                        {{-- <button type="button" data-toggle-password="password"
                            style="position:absolute;right:1rem;top:50%;transform:translateY(-50%);background:none;border:none;color:var(--text-muted);cursor:pointer;font-size:0.85rem">👁</button>
                        --}}
                        <button type="button" data-toggle-password="password" id="show-password"
                            style="position:absolute;right:1rem;top:50%;transform:translateY(-50%);background:none;border:none;color:var(--text-muted);cursor:pointer;font-size:0.85rem">~_~</button>
                    </div>
                    <small style="color:var(--text-muted);font-size:0.72rem;display:block;margin-top:0.3rem">At least 8
                        characters</small>
                </div>
                <div class="form-group">
                    <label for="password">Confirm Password</label>
                    <div style="position:relative">
                        <input type="password" id="password" name="confirm_password" class="form-control" minlength="8"
                            required>
                        {{-- <button type="button" data-toggle-password="password"
                            style="position:absolute;right:1rem;top:50%;transform:translateY(-50%);background:none;border:none;color:var(--text-muted);cursor:pointer;font-size:0.85rem">👁</button>
                        --}}
                        <button type="button" data-toggle-password="password" id="show-password"
                            style="position:absolute;right:1rem;top:50%;transform:translateY(-50%);background:none;border:none;color:var(--text-muted);cursor:pointer;font-size:0.85rem">~_~</button>
                    </div>
                    <small style="color:var(--text-muted);font-size:0.72rem;display:block;margin-top:0.3rem">At least 8
                        characters</small>
                </div>

                {{-- <div class="form-group">
                    <label for="confirm_password">Confirm Password</label>
                    <input type="password" id="confirm_password" name="confirm_password" class="form-control" required>
                </div> --}}

                {{-- <div style="display:flex;align-items:flex-start;gap:0.5rem;margin-bottom:1.5rem">
                    <input type="checkbox" id="newsletter" name="newsletter" value="1"
                        style="accent-color:var(--gold);margin-top:2px">
                    <label for="newsletter" style="font-size:0.82rem;color:var(--text-muted);cursor:pointer">Subscribe
                        to our newsletter for exclusive offers and new arrivals.</label>
                </div> --}}

                <button type="submit" class="btn btn-primary btn-block">Create Account</button>

                <p class="auth-footer" style="margin-top:1rem">By creating an account, you agree to our <a
                        href="/user/terms">Terms of Service</a> and <a href="/user/privacy">Privacy
                        Policy</a>.</p>
            </form>
        </div>

    </div>

    @vite(["resources/js/app.js"])
</body>

</html>
