################################################################################
# IMPORTS
################################################################################
from flask_wtf          import FlaskForm
from wtforms            import StringField
from wtforms            import IntegerField
from wtforms            import SubmitField
from wtforms            import validators
from flask              import session

################################################################################
# CONSTANTS
################################################################################
FR_LABELS = [
  "Email utilisé pour le crénau",
  "Numéro De Badge utilisé pour le crénau",
  "Valider"
]

EN_LABELS = [
  "Email used for the booking",
  "Badge Number used for the booking",
  "Submit"
]

FR_VALIDATION_MSG = [
  "Le numéro de badge doit faire entre 1 et 3 caractères.",
  "Veuillez rentrer un email valide."
]

EN_VALIDATION_MSG = [
  "Badge number length must be comprised between 1 and 3.",
  "Please enter a valid email."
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
def CreateCheckSlotForm():

    class DynamicForm(FlaskForm):
      pass

    # Get the day name
    if session.get('lang', 'fr') == 'en':
      emailLabel  = EN_LABELS[0]
      badgeLabel  = EN_LABELS[1]
      submitLabel = FR_LABELS[2]
      badgeError  = EN_VALIDATION_MSG[0]
      emailError  = EN_VALIDATION_MSG[1]
    else:
      emailLabel  = FR_LABELS[0]
      badgeLabel  = FR_LABELS[1]
      submitLabel = FR_LABELS[2]
      badgeError  = FR_VALIDATION_MSG[0]
      emailError  = FR_VALIDATION_MSG[1]


    field = IntegerField(badgeLabel, [validators.DataRequired(), validators.NumberRange(min=1, max=999, message=badgeError)])
    setattr(DynamicForm, "badgeNumber", field)

    field = StringField(emailLabel, [validators.DataRequired(), validators.Email(message=emailError)])
    setattr(DynamicForm, "email", field)

    field = SubmitField(submitLabel)
    setattr(DynamicForm, "submit", field)

    return DynamicForm