################################################################################
# IMPORTS
################################################################################
from flask_wtf          import FlaskForm
from wtforms            import BooleanField
from wtforms            import StringField
from wtforms            import IntegerField
from wtforms            import RadioField
from wtforms            import SubmitField
from wtforms            import validators
from flask              import session
from config             import Config
from database           import DatabaseManager

################################################################################
# CONSTANTS
################################################################################
FR_LABELS = [
  "Email",
  "Numéro De Badge",
  "Nombre De Participants",
  "Choix Du Crénau",
  "Je confirme que je serais présent 5 minutes avant que mon crénau commence: ",
  "Reserver Le Crénau"
]

EN_LABELS = [
  "Email",
  "Badge Number",
  "Number Of Participants",
  "Slot Selection",
  "I confirm that I will be present 5 minutes before my booked slot start: ",
  "Book Slot"
]

FR_VALIDATION_MSG = [
  "Le numéro de badge doit faire entre 1 et 3 caractères.",
  "Veuillez rentrer un email valide."
]

EN_VALIDATION_MSG = [
  "Badge number length must be comprised between 1 and 3.",
  "Please enter a valid email."
]

FR_CHOICES = [
  ("Seul", "Seul"),
  ("Entre 2 et 5", "Entre 2 et 5"),
  ("Plus de 5", "Plus de 5")
]

EN_CHOICES = [
  ("Alone", "Alone"),
  ("2 to 5", "2 to 5"),
  ("More than 5", "More than 5")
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
def CreateBookSlotForm(config : Config, dbManager : DatabaseManager):

    class DynamicForm(FlaskForm):
      pass

    # Get the day name
    if session.get('lang', 'fr') == 'en':
      emailLabel = EN_LABELS[0]
      badgeLabel = EN_LABELS[1]
      participantsCountLabel = EN_LABELS[2]
      timeSlotLabel = EN_LABELS[3]
      confirmationLabel = EN_LABELS[4]
      submitLabel = EN_LABELS[5]

      badgeError = EN_VALIDATION_MSG[0]
      emailError = EN_VALIDATION_MSG[1]

      participantsCountChoices = EN_CHOICES
    else:
      emailLabel = FR_LABELS[0]
      badgeLabel = FR_LABELS[1]
      participantsCountLabel = FR_LABELS[2]
      timeSlotLabel = FR_LABELS[3]
      confirmationLabel = FR_LABELS[4]
      submitLabel = FR_LABELS[5]

      badgeError = FR_VALIDATION_MSG[0]
      emailError = FR_VALIDATION_MSG[1]

      participantsCountChoices = FR_CHOICES

    timeSlotsChoices = GenerateTimeSlots(config, dbManager)

    field = IntegerField(badgeLabel, [validators.DataRequired(), validators.NumberRange(min=1, max=999, message=badgeError), ValidateBadgeNumber])
    setattr(DynamicForm, "badgeNumber", field)

    field = StringField(emailLabel, [validators.DataRequired(), validators.Email(message=emailError)])
    setattr(DynamicForm, "email", field)

    field = RadioField(participantsCountLabel, [validators.DataRequired()], choices=participantsCountChoices)
    setattr(DynamicForm, "participantsCount", field)

    field = RadioField(timeSlotLabel, [validators.DataRequired()], choices=timeSlotsChoices)
    setattr(DynamicForm, "timeSlot", field)

    field = BooleanField(confirmationLabel, [validators.DataRequired()])
    setattr(DynamicForm, "agreement", field)

    field = SubmitField(submitLabel)
    setattr(DynamicForm, "submit", field)

    return DynamicForm


def GenerateTimeSlots(config : Config, dbManager : DatabaseManager):
  choices = []

  for timeMin in range(config.slotStartTime, config.slotEndTime, config.slotDuration):
    minutes = timeMin % 60
    hours = timeMin // 60
    slotStr = "{:02d}:{:02d}".format(hours, minutes)
    if dbManager.SlotAvailable(slotStr):
      choices.append((slotStr, slotStr))

  return choices

def ValidateBadgeNumber(form, field):
  if session.get('lang', 'fr') == 'en':
    badgeError = EN_VALIDATION_MSG[0]
  else:
    badgeError = FR_VALIDATION_MSG[0]

  # TODO: Check the registry for valid badge number