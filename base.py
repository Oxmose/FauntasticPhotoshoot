################################################################################
# IMPORTS
################################################################################
from config                      import Config
from apperror                    import AppError
from bookslotform                import CreateBookSlotForm
from checkslotform               import CreateCheckSlotForm
from cancelslotform              import CreateCancelSlotForm
from adminform                   import CreateAdminLoginForm
from database                    import DatabaseManager
from flask_babel                 import Babel
from flask                       import Flask
from flask                       import Blueprint
from flask                       import request
from flask                       import redirect
from flask                       import session
from flask                       import url_for
from flask                       import render_template
from flask_mail                  import Mail
from flask_mail                  import Message
from flask_wtf.csrf              import CSRFProtect
from hashlib                     import sha512
################################################################################
# CONSTANTS
################################################################################
CONFIG_FILE_PATH = "app/config.json"

FR_DAYS = [
  "Lundi",
  "Mardi",
  "Mercredi",
  "Jeudi",
  "Vendredi",
  "Samedi",
  "Dimanche"
]

EN_DAYS = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday"
]

#######################
# Templates
HOME_TEMPLATE               = "multilingual/home.html"
ERROR_TEMPLATE              = "multilingual/error.html"
BOOKSLOT_TEMPLATE           = "multilingual/bookslot.html"
BOOKSLOT_CONFIRM_TEMPLATE   = "multilingual/booked.html"
BOOKING_CHECK_TEMPLATE      = "multilingual/booking.html"
BOOKING_CHECK_INFO_TEMPLATE = "multilingual/booking_info.html"
BOOKING_CANCELED_TEMPLATE   = "multilingual/booking_canceled.html"
ADMIN_PANEL_TEMPLATE        = "multilingual/admin.html"

################################################################################
# GLOBAL VARIABLES
################################################################################
app = Flask(__name__)
app.config['SECRET_KEY']                     = "faunphotoshoot"
app.config['WTF_CSRF_TIME_LIMIT']            = 3600
app.config['WTF_CSRF_SSL_STRICT']            = True
app.config['SQLALCHEMY_DATABASE_URI']        = "sqlite:///site.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAIL_USE_TLS']                   = True
app.config['MAIL_USE_SSL']                   = False

csrf         = CSRFProtect(app)
babel        = None
dbManager    = None
mail         = None
config       = Config()
error        = AppError.NO_ERROR
multilingual = Blueprint('multilingual', __name__, template_folder='templates')

################################################################################
# ROUTES
################################################################################
@multilingual.route('/')
def index():
  '''
  Home route handler function. This function will prepare and return the home
  page.

      Parameters:
          None

      Returns:
          template (str): A string that contains the rendered home
          page.
  '''
  session['url'] = url_for('multilingual.index')
  if error == AppError.NO_ERROR:
    # Get the day name
    if session.get('lang', 'fr') == 'en':
      dayStr = EN_DAYS[config.dateDay]
    else:
      dayStr = FR_DAYS[config.dateDay]

    availableSlotsCount, totalSlotsCount = GetSlotsInformation()

    # Render the template
    template = render_template(HOME_TEMPLATE,
                               edition_number = config.edition,
                               title = "Fauntastic " + str(config.edition) + " Photoshoot",
                               day = dayStr,
                               date = config.dateReadable,
                               location = config.location,
                               slot_start_hour = config.slotStartTime // 60,
                               slot_start_minute = config.slotStartTime % 60,
                               slot_end_hour = config.slotEndTime // 60,
                               slot_end_minute = config.slotEndTime % 60,
                               walkin_start_hour = config.walkinStartTime // 60,
                               walkin_start_minute = config.walkinStartTime % 60,
                               walkin_end_hour = config.walkinEndTime // 60,
                               walkin_end_minute = config.walkinEndTime % 60,
                               slot_duration = config.slotDuration,
                               slot_available = availableSlotsCount,
                               max_slots = totalSlotsCount)
  else:
    template = render_template(ERROR_TEMPLATE, error = error)

  return template

@multilingual.route('/bookslot', methods=['GET', 'POST'])
def bookslot():
  '''
  Slot booking route handler function. This function will prepare and return the
  page used to book a new slot for the shoot.

      Parameters:
          None

      Returns:
          template (str): A string that contains the rendered slot booking page.
  '''
  session['url'] = url_for('multilingual.bookslot')
  regError = None
  if error == AppError.NO_ERROR:
    # Get the day name
    if session.get('lang', 'fr') == 'en':
      dayStr = EN_DAYS[config.dateDay]
    else:
      dayStr = FR_DAYS[config.dateDay]

    # Create the form
    BookSlotForm = CreateBookSlotForm(config, dbManager)
    form = BookSlotForm()

    if form.validate_on_submit():
      badgeNumber = form.badgeNumber.data
      email = form.email.data
      participantsCount = form.participantsCount.data
      timeSlot = form.timeSlot.data
      agreement = form.agreement.data

      nickname = dbManager.GetBadgeNickname(badgeNumber)

      regError, cancelCode = RegisterSlot(badgeNumber, nickname, email, participantsCount, timeSlot, agreement)

      if regError == AppError.NO_ERROR:
        msg = Message(subject='Fauntastic ' + str(config.edition) + ' Photoshoot Confirmation',
                      sender='alexy.torresa@gmail.com',
                      recipients=[email])
        msg.body = "==== Fauntastic 7 Photoshoot ====\n"
        msg.body += "English will follow\n"
        msg.body += "----\n\n"
        msg.body += "Bonjour " + nickname + ", merci d'avoir réservé un crénau pour le photoshoot de Fauntastic " + str(config.edition) + "!\n"
        msg.body += "Ton crénau à bien été reservé. Le crénau est à " + str(timeSlot) + ".\n"
        msg.body += "Ton code d'annulation pour annuler ton crénau est le " + str(cancelCode) + ".\n"
        msg.body += "A très bientot!\n"
        msg.body += "----\n\n"
        msg.body += "Hello " + nickname + ", thank you for booking a photoshoot slot at Fauntastic " + str(config.edition) + "!\n"
        msg.body += "Your slot has been booked at " + str(timeSlot) + ".\n"
        msg.body += "You cancelation code to cancel you booking is " + str(cancelCode) + ".\n"
        msg.body += "See you soon!\n"
        mail.send(msg)

      # Render the template
      template = render_template(BOOKSLOT_CONFIRM_TEMPLATE,
                                 edition_number = config.edition,
                                 title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                 error = int(regError),
                                 email = email,
                                 time_slot = timeSlot,
                                 badge_number = badgeNumber,
                                 nickname = nickname,
                                 cancel_code = cancelCode)
    else:
      # Render the template
      template = render_template(BOOKSLOT_TEMPLATE,
                                 edition_number = config.edition,
                                 title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                 day = dayStr,
                                 date = config.dateReadable,
                                 location = config.location,
                                 slot_start_hour = config.slotStartTime // 60,
                                 slot_start_minute = config.slotStartTime % 60,
                                 slot_end_hour = config.slotEndTime // 60,
                                 slot_end_minute = config.slotEndTime % 60,
                                 slot_duration = config.slotDuration,
                                 form = form,
                                 available = dbManager.GetSlotsCount())
  else:
    template = render_template(ERROR_TEMPLATE, error = error)

  return template

@multilingual.route('/booking', methods=['GET', 'POST'])
def booking():
  '''
  Slot checker route handler function. This function will prepare and return the
  page used to check a booked slot for the shoot.

      Parameters:
          None

      Returns:
          template (str): A string that contains the rendered slot check page.
  '''
  session['url'] = url_for('multilingual.booking')
  if error == AppError.NO_ERROR:

    # Check if a booking is already in session
    badgeNumber = session.get("badgenumber", "")
    email = session.get("email", "")

    if badgeNumber != "" and email != "":
      infoValid = True

    else:
      # Create the form
      CheckSlotForm = CreateCheckSlotForm()
      form = CheckSlotForm()

      if form.validate_on_submit():
        badgeNumber = form.badgeNumber.data
        email = form.email.data

        infoValid = True

      else:
        # Render the template
        template = render_template(BOOKING_CHECK_TEMPLATE,
                                   edition_number = config.edition,
                                   title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                   form = form)
        infoValid = False

    if infoValid:
      session["badgenumber"] = badgeNumber
      session["email"] = email

      template = redirect(url_for('multilingual.bookinginfo'))

  else:
    template = render_template(ERROR_TEMPLATE, error = error)

  return template

@multilingual.route('/bookinginfo', methods=['GET', 'POST'])
def bookinginfo():
  '''
  Slot checker route handler function. This function will prepare and return the
  page used to check a booked slot for the shoot.

      Parameters:
          None

      Returns:
          template (str): A string that contains the rendered slot check page.
  '''
  session['url'] = url_for('multilingual.bookinginfo')
  if error == AppError.NO_ERROR:

    badgeNumber = session.get("badgenumber", "")
    email = session.get("email", "")

    # If no badge has been provided
    if badgeNumber != "" and email != "":
      # Check if a booking is already in session
      badgeNumber = session.get("badgenumber", "")
      email = session.get("email", "")


      checkError, timeSlot, nickname = GetSlotInformation(badgeNumber, email)

      # Save info
      if checkError == AppError.NO_ERROR:
        session["badgenumber"] = badgeNumber
        session["email"] = email

        # Create the form
        CancelSlotForm = CreateCancelSlotForm()
        form = CancelSlotForm()

        if form.validate_on_submit():
          cancelationCode = form.cancelCode.data

          cancelResult = CancelSlotFromDB(timeSlot, badgeNumber, cancelationCode)

          if cancelResult == AppError.NO_ERROR:
            session["badgenumber"] = ""
            session["email"] = ""

            msg = Message(subject='Fauntastic ' + str(config.edition) + ' Photoshoot',
                      sender='alexy.torresa@gmail.com',
                      recipients=[email])
            msg.body = "==== Fauntastic 7 Photoshoot ====\n"
            msg.body += "English will follow\n"
            msg.body += "----\n\n"
            msg.body += "Bonjour " + nickname + ", ton crénau pour le photoshoot de Fauntastic " + str(config.edition) + " à bien été annulé.\n"
            msg.body += "A très bientot!\n"
            msg.body += "----\n\n"
            msg.body += "Hello " + nickname + ", your booked slot for the photoshoot at Fauntastic " + str(config.edition) + " has correctly been canceled.\n"
            msg.body += "See you soon!\n"
            mail.send(msg)

            template = render_template(BOOKING_CANCELED_TEMPLATE,
                                       edition_number = config.edition,
                                       title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                       email = email,
                                       time_slot = timeSlot,
                                       badge_number = badgeNumber,
                                       nickname = nickname)
          else:
            # Render the template
            template = render_template(BOOKING_CHECK_INFO_TEMPLATE,
                                    edition_number = config.edition,
                                    title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                    error = int(cancelResult),
                                    email = email,
                                    time_slot = timeSlot,
                                    badge_number = badgeNumber,
                                    nickname = nickname,
                                    form = form)
        else:
          # Render the template
          template = render_template(BOOKING_CHECK_INFO_TEMPLATE,
                                    edition_number = config.edition,
                                    title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                    error = int(checkError),
                                    email = email,
                                    time_slot = timeSlot,
                                    badge_number = badgeNumber,
                                    nickname = nickname,
                                    form = form)
      else:
        template = redirect(url_for('multilingual.booking'))
        session["badgenumber"] = ""
        session["email"] = ""

    else:
      template = redirect(url_for('multilingual.booking'))

  else:
    template = render_template(ERROR_TEMPLATE, error = error)

  return template

@multilingual.route('/zoublonix', methods=['GET', 'POST'])
def adminpage():
  if error == AppError.NO_ERROR:

    # Check if an admin is already in session
    adminLogin = session.get("adminlogin", "")
    adminPass = session.get("adminpass", "")

    if adminLogin != "" and adminPass != "":
      infoValid = True
    else:
      # Create the form
      AdminLoginForm = CreateAdminLoginForm()
      form = AdminLoginForm()

      if form.validate_on_submit():
        adminLogin = form.adminLogin.data
        adminPass = sha512(form.adminPass.data.encode("utf-8")).hexdigest()

        infoValid = True

      else:
        # Render the template
        template = render_template(ADMIN_PANEL_TEMPLATE,
                                   edition_number = config.edition,
                                   title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                   form = form,
                                   data_info = None)
        infoValid = False

    if infoValid:
      if adminLogin == config.adminLogin and adminPass == config.adminPass:
        # Save session
        session["adminlogin"] = adminLogin
        session["adminpass"] = adminPass

        # Get the data to display
        dataInfo = GetBookingList()
        template = render_template(ADMIN_PANEL_TEMPLATE,
                                   edition_number = config.edition,
                                   title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                   form = None,
                                   data_info = dataInfo)
      else:
        # Create the form
        AdminLoginForm = CreateAdminLoginForm()
        form = AdminLoginForm()

        session["adminlogin"] = ""
        session["adminpass"] = ""

        # Render the template
        template = render_template(ADMIN_PANEL_TEMPLATE,
                                   edition_number = config.edition,
                                   title = "Fauntastic " + str(config.edition) + " Photoshoot",
                                   form = form,
                                   data_info = None)

  else:
    template = render_template(ERROR_TEMPLATE, error = error)

  return template


@multilingual.route('/lang=<lang>')
def setLanguage(lang = "en"):
  session['lang'] = lang
  if 'url' in session:
    return redirect(session['url'])
  else:
    return redirect(url_for('multilingual.index'))

@multilingual.route('/forgetsession')
def forgetSession():
  session["badgenumber"] = ""
  session["email"] = ""
  if 'url' in session:
    return redirect(session['url'])
  else:
    return redirect(url_for('multilingual.index'))

@multilingual.route('/disconnectadmin')
def disconnectAdmin():
  session["adminlogin"] = ""
  session["adminpass"] = ""

  return redirect(url_for('multilingual.adminpage'))

@multilingual.route('/zoublonixset/<slotid>/<action>')
def zoublonixset(slotid = -1, action = 1):
  adminLogin = session.get("adminlogin", "")
  adminPass = session.get("adminpass", "")

  if adminLogin == config.adminLogin and adminPass == config.adminPass:
    dbManager.SetSlotStatus(slotid, action)

  return redirect(url_for('multilingual.adminpage'))

################################################################################
# FUNCTIONS
################################################################################
def getBabelLocale():
  # Get the current lang parameter from session
  if request.args.get('lang'):
    session['lang'] = request.args.get('lang')
  return session.get('lang', 'fr')

@multilingual.context_processor
def injectConfigurationVar():
  # Build the available languages disctionary
  info = dict(AVAILABLE_LANGUAGES = config.LANGUAGES,
              CURRENT_LANGUAGE    = session.get('lang',
                                                 request.accept_languages.best_match(config.LANGUAGES.keys())))
  return info

def RegisterSlot(badgeNumber, nickname, email, participantsCount, timeSlot, agreement):
  error = AppError.NO_ERROR
  cancelCode = -1

  # Lock the database
  dbManager.Lock()

  # Check if the badge number already exist
  if not dbManager.BadgeNumberExists(badgeNumber):
    # Check if the slot is available
    if dbManager.SlotAvailable(timeSlot):
      # Update the database
      error, cancelCode = dbManager.AddBooking(badgeNumber, nickname, email, participantsCount, timeSlot, agreement)
    else:
      error = AppError.SLOT_NOT_AVAILABLE
  else:
    error = AppError.BADGE_ALREADY_EXISTS

  # Unlock the database
  dbManager.Unlock()

  return error, cancelCode

def GetSlotInformation(badgeNumber, email):
  # Lock the database
  dbManager.Lock()

  error, timeSlot, nickname = dbManager.GetTimeSlotInfo(badgeNumber, email)

  # Unlock the database
  dbManager.Unlock()

  return error, timeSlot, nickname

def CancelSlotFromDB(timeSlot, badgeNumber, cancelationCode):
  error = AppError.NO_ERROR

  # Lock the database
  dbManager.Lock()

  # Check if the cancelation is valid
  if dbManager.CheckCancelationCode(timeSlot, badgeNumber, cancelationCode):
    error = dbManager.RemoveBooking(timeSlot)
  else:
    error = AppError.INVALID_CANCELATION

  # Unlock the database
  dbManager.Unlock()

  return error

def GetBookingList():
  # Lock the database
  dbManager.Lock()

  # Get the bookings
  bookings = dbManager.GetBookings()

  # Unlock the database
  dbManager.Unlock()

  return bookings

def GetSlotsInformation():
  totalCount = 0
  availableCount = dbManager.GetSlotsCount()

  totalCount = (config.slotEndTime - config.slotStartTime) // config.slotDuration
  if ((config.slotEndTime - config.slotStartTime) % config.slotDuration) != 0:
    totalCount += 1


  availableCount = totalCount - availableCount
  return availableCount, totalCount
################################################################################
# CLASSES
################################################################################
# None

################################################################################
#                                     MAIN                                     #
################################################################################

if __name__ == '__main__':
  # Load the configuration
  error = config.ReadConfig(CONFIG_FILE_PATH)

  if error != AppError.NO_ERROR:
    print("Error: Failed to load configuration. {}".format(error))

  # Set the DB
  dbManager = DatabaseManager(app)

  # Init Babel
  Babel(app, locale_selector = getBabelLocale)
  app.register_blueprint(multilingual)

  # Init the mail app
  app.config['MAIL_SERVER']   = config.mailServer
  app.config['MAIL_PORT']     = config.mailPort
  app.config['MAIL_USERNAME'] = config.mailUsername
  app.config['MAIL_PASSWORD'] = config.mailPassword
  mail = Mail(app)

  # Run application
  app.run(debug=True)

