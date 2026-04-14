################################################################################
# IMPORTS
################################################################################
from flask_wtf          import FlaskForm
from wtforms            import IntegerField
from wtforms            import SubmitField
from wtforms            import validators
from flask              import session

################################################################################
# CONSTANTS
################################################################################
FR_LABELS = [
  "Code d'annulation",
  "Annuler la reservation"
]

EN_LABELS = [
  "Cancelation code",
  "Cancel booking"
]

FR_VALIDATION_MSG = [
  "Le numéro d'annulation doit faire 6 chiffres de long.",
]

EN_VALIDATION_MSG = [
  "The cancelation number must be 6 characters long.",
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
def CreateCancelSlotForm():

    class DynamicForm(FlaskForm):
      pass

    # Get the day name
    if session.get('lang', 'fr') == 'en':
      cancelationNumberLabel  = EN_LABELS[0]
      submitLabel = EN_LABELS[1]
      error  = EN_VALIDATION_MSG[0]
    else:
      cancelationNumberLabel  = FR_LABELS[0]
      submitLabel = FR_LABELS[1]
      error  = FR_VALIDATION_MSG[0]


    field = IntegerField(cancelationNumberLabel, [validators.DataRequired(), validators.NumberRange(min=100000, max=999999, message=error)])
    setattr(DynamicForm, "cancelCode", field)

    field = SubmitField(submitLabel)
    setattr(DynamicForm, "submit", field)

    return DynamicForm