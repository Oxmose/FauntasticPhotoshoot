################################################################################
# IMPORTS
################################################################################
from flask_wtf          import FlaskForm
from wtforms            import StringField
from wtforms            import SubmitField
from wtforms            import PasswordField
from wtforms            import validators
from flask              import session

################################################################################
# CONSTANTS
################################################################################
FR_LABELS = [
  "Nom d'utilisateur",
  "Mode de passe",
  "Connection"
]

EN_LABELS = [
  "Login",
  "Password",
  "Connect"
]

################################################################################
# GLOBAL VARIABLES
################################################################################
# None

################################################################################
# FUNCTIONS
################################################################################
# None

################################################################################
# CLASSES
################################################################################
def CreateAdminLoginForm():

    class DynamicForm(FlaskForm):
      pass

    # Get the day name
    if session.get('lang', 'fr') == 'en':
      loginLabel  = EN_LABELS[0]
      passLabel = EN_LABELS[1]
      submitLabel = EN_LABELS[2]
    else:
      loginLabel  = FR_LABELS[0]
      passLabel = FR_LABELS[1]
      submitLabel = FR_LABELS[2]


    field = StringField(loginLabel, [validators.DataRequired()])
    setattr(DynamicForm, "adminLogin", field)
    field = PasswordField(passLabel, [validators.DataRequired()])
    setattr(DynamicForm, "adminPass", field)

    field = SubmitField(submitLabel)
    setattr(DynamicForm, "submit", field)

    return DynamicForm