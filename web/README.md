# The question box

Where questions from Lady Desire's website wait until the streaming PC picks them up. Two small tables and one function, `tpn-ask`, in the `aim-tv` Supabase project.

- The website can only put a question in. It can't read anything back. One question per visitor every twenty minutes.
- The streaming PC makes up its own password the first time it runs and keeps it in `.env`. The box remembers the first one it meets, as a hash, and answers nobody else. Until then the box is closed.
- A question is deleted half an hour after the PC collects it, or after a week if it never does. The box keeps a first name, the question and a one-way fingerprint for the twenty-minute rule. It never keeps an address.

## Letting the PC in, on the day she goes on the air

The sign-up is closed until then, so nobody else can take the PC's place. Run this in the `aim-tv` project, then start her show within the day. Run it again if the PC is ever replaced.

    update public.tpn_desks set key_hash = null, claimed_at = null, claim_until = now() + interval '1 day' where show = 'desire';
