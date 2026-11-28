# South SJ coupon drops

A shared checklist for dropping coupons and pizzas at businesses around Mountain Mike's Pizza, 4116 Monterey Rd, San Jose.

It has three lists: the Aborn Square route, the Blossom Hill route and team-lunch offices within 5 miles. Each is split into drives or areas. Everyone on the team can mark a business **Done** or **Avoid**, see who marked it and when, and assign each area to a person. Marks are saved in Supabase and show up on everyone's phone within about 15 seconds.

## Setup (once)

1. Open the Supabase SQL Editor for the project the website uses.
2. Open `setup.sql`, replace `PUT-YOUR-PASSCODE-HERE` at the bottom with the team passcode, and run it.
3. In this repository's GitHub settings, open **Pages** and set the source to **Deploy from a branch**, branch `main`, folder `/ (root)`.

Share the Pages link and the passcode with the team. To change the passcode later, run only the last statement of `setup.sql` again with the new one. Everyone will be asked for it on their next visit.

## Updating the lists

`index.html` is built from the route files in the pizza-marketing project:

```
python3 build-site.py
```

Then commit and push `index.html`. Marks stay attached to each business by its name and address.

## Notes

- The page uses the website's public Supabase key. Without the passcode, the tables can't be read or changed.
- Business details come from OpenStreetMap and can be out of date.
- Add `?demo=1` to the address to try the page without saving anything.
