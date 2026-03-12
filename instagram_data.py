import instaloader


def get_profile(username):
    """Fetch public profile data from Instagram."""
    loader = instaloader.Instaloader()

    try:
        profile = instaloader.Profile.from_username(loader.context, username)
    except instaloader.exceptions.ProfileNotExistsException:
        return {"error": f"Profile '@{username}' does not exist."}
    except instaloader.exceptions.ConnectionException:
        return {"error": "Could not connect to Instagram. Try again later."}
    except Exception:
        return {"error": "An unexpected error occurred while fetching the profile."}

    return {
        "username": profile.username,
        "followers": profile.followers,
        "following": profile.followees,
        "posts": profile.mediacount,
        "bio": profile.biography or "No bio",
        "profile_pic": profile.profile_pic_url,
    }