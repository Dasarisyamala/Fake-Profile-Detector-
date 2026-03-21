import csv
import os
import time

import instaloader


def get_profile(username):
    """Fetch profile data from Instagram. Supports login for private accounts."""
    loader = instaloader.Instaloader()
    
    # --- PRIVATE ACCOUNT LOGIN (OPTIONAL) ---
    # If you want to check private accounts, you MUST log in.
    # Replace 'YOUR_USERNAME' with your actual Instagram username.
    # Run 'instaloader --login YOUR_USERNAME' in your terminal first to save session.
    # IG_USER = "YOUR_USERNAME" 
    # try:
    #     loader.load_session_from_file(IG_USER)
    # except FileNotFoundError:
    #     pass # Proceed as guest if no session file
    # ----------------------------------------

    try:
        profile = instaloader.Profile.from_username(loader.context, username)
        
        # Check if the account is private and we don't have access
        is_private = profile.is_private
        
        return {
            "username": profile.username,
            "followers": profile.followers,
            "following": profile.followees,
            "posts": profile.mediacount,
            "bio": profile.biography or "No bio",
            "profile_pic": profile.profile_pic_url,
            "is_private": is_private,
            "note": "Private Account - Stats may be limited" if is_private else ""
        }
    except instaloader.exceptions.ProfileNotExistsException:
        return {"error": f"Profile '@{username}' does not exist."}
    except instaloader.exceptions.ConnectionException:
        return {"error": "Could not connect to Instagram. Try again later."}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {str(e)}"}


def fetch_profiles(usernames, sleep_seconds=0.5):
    """Fetch many Instagram profiles and return successful records only."""
    records = []
    for raw_username in usernames:
        username = raw_username.strip().lstrip("@")
        if not username:
            continue

        data = get_profile(username)
        if "error" in data:
            continue

        records.append(
            {
                "username": data["username"],
                "followers": int(data["followers"]),
                "following": int(data["following"]),
                "posts": int(data["posts"]),
            }
        )
        time.sleep(sleep_seconds)

    return records


def save_profiles_as_dataset(records, label, output_path, append=True):
    """Save profile records to a CSV using project training schema."""
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    write_header = True
    if append and os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        write_header = False

    mode = "a" if append else "w"
    with open(output_path, mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["followers", "following", "posts", "label"],
        )
        if write_header:
            writer.writeheader()

        for rec in records:
            writer.writerow(
                {
                    "followers": rec["followers"],
                    "following": rec["following"],
                    "posts": rec["posts"],
                    "label": int(label),
                }
            )


def collect_and_save_dataset(usernames, label, output_path, sleep_seconds=0.5, append=True):
    """Convenience wrapper that fetches usernames and writes training rows."""
    records = fetch_profiles(usernames, sleep_seconds=sleep_seconds)
    if not records:
        return 0

    save_profiles_as_dataset(records, label=label, output_path=output_path, append=append)
    return len(records)