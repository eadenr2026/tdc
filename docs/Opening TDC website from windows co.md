&#x20;Opening TDC website from windows command prompt



* used "cd" to navigate to the project folder
* received a "ModuleNotFoundError" 

  * means python was running the file but could not find flask
  * I already had a venv folder so i just needed to activate it:

    * venv\\Scripts\\activate
    * pip install flask



* Ran the app through windows command prompt

  1. python app.py
  2. copy and pasted URL into browser
  3. Ctrl+C to stop





* Next step is to finish the voting mechanisms for "Tha Clipboard"

  * Write a query that saves a users choice, linked to the clip in club\_clips and the user in "user\_accounts". Limit each user to 1 vote per clip

    * Need a 3rd table, "votes", holding a user ID and a clip ID as foreign keys
    * let database enfore the limit with a UNIQUE constraint on the user ID along for 1 total, or on the user ID and clip ID together for 1 per clip
    * Get the user ID from the login session, not from the for, so nobody can vote as someone else
    * decide what happens on a second try: block w/ a message or let them change their vote

