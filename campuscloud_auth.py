from config import supabase


# Register a new user
def register_user(email, password):

    try:
        response = supabase.auth.sign_up({
            "email": email,
            "password": password
        })

        if response.user:
            return True, "Registration successful! Check your email for verification."

        return False, "Registration failed."

    except Exception as e:
        return False, str(e)


# Login existing user
def login_user(email, password):

    try:
        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        if response.session:
            return True, response.user, "Login successful!"

        return False, None, "Please verify your email first."

    except Exception as e:
        return False, None, str(e)


# Logout user
def logout_user():

    try:
        supabase.auth.sign_out()
        return True

    except Exception:
        return False