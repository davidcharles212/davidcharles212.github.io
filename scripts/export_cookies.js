// Run this in browser console while logged into a forum.
// Copy the output and save as JSON for bulk import.
//
// Usage:
//   1. Log into a forum (Simpcity, SocialMediaGirls, Nudostar)
//   2. Open browser DevTools (F12) -> Console tab
//   3. Paste this script and press Enter
//   4. Copy the JSON output
//   5. Save to a .json file or paste into the bulk import UI

;(function () {
  var cookies = {}
  document.cookie.split(';').forEach(function (c) {
    var parts = c.trim().split('=')
    var key = parts[0]
    var val = parts.slice(1).join('=')
    if (key.startsWith('xf_')) {
      cookies[key] = val
    }
  })

  var account = {
    platform: window.location.hostname.includes('simpcity')
      ? 'simpcity'
      : window.location.hostname.includes('socialmediagirls')
        ? 'socialmediagirls'
        : window.location.hostname.includes('nudostar')
          ? 'nudostar'
          : 'unknown',
    username: 'YOUR_USERNAME_HERE',
    cookies: cookies,
  }

  console.log(JSON.stringify(account, null, 2))
  return account
})()
