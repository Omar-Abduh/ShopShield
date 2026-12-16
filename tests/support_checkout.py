import re


def review_token(client):
    page = client.get('/cart')
    assert page.status_code == 200
    match = re.search(rb'name="review" value="([^"]+)"', page.data)
    return match[1].decode() if match else ''
