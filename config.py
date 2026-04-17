################################################################################
# IMPORTS
################################################################################
import json
import datetime

from apperror import AppError

################################################################################
# CONSTANTS
################################################################################
# None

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
class Config(object):
  """
  Configuration wrapper. This class provides the abstraction for loading and
  handling the configuration.

  Constants
  ----------
  DEBUG
  LANGUAGES

  Attributes
  ----------
  dbName: Name of the database used to store the persistent data.
  slotStartTime: Time, in minutes since start of the day, at which the shoot
  starts.
  slotEndTime: Time, in minutes since start of the day, at which the shoot ends.
  walkinStartTime: Time, in minutes since start of the day, at which the shoot
  starts for walkin sessions.
  walkinEndTime: Time, in minutes since start of the day, at which the shoot ends
  for walking sessions.
  slotDuration: Duration in minutes of a shoot slot.
  dateTimestamp: Timestamp of the day at which the shoot takes place.
  configFilePath: Path to the configuration file.
  checkBadge: Tells if the application should check the badge number.
  edition: The edition number.
  location: The location at which the shoot takes place.

  Methods
  -------
  __init__
  ReadConfig

  """

  """ Defines if the application runs in debug mode. """
  DEBUG = True
  """ Defines the languages accepted by the application. """
  LANGUAGES = {
    'en': 'English',
    'fr': 'French'
  }

  def __init__(self):
    '''
    Initializes the Config object. Sets default values to the attributes.

        Parameters:
            self: The object to construct.

        Returns:
            None.
    '''
    self.dbName          = "UNKNOWN"
    self.slotStartTime   = -1
    self.slotEndTime     = -1
    self.slotDuration    = -1
    self.walkinStartTime = -1
    self.walkinEndTime   = -1
    self.dateTimestamp   = -1
    self.configFilePath  = ""
    self.dateDay         = ""
    self.dateReadable    = ""
    self.checkBadge      = False
    self.edition         = -1
    self.location        = ""
    self.adminLogin      = ""
    self.adminPass       = ""
    self.mailServer      = ""
    self.mailPort        = ""
    self.mailUsername    = ""
    self.mailPassword    = ""

  def ReadConfig(self, configFilePath : str) -> AppError:
    '''
    Reads the configuration from the configuration file. The configuration
    ocject is initialized with the values read from the file.

        Parameters:
            self: The configuration object to use.
            configFilePath (str): The path to the configuration file.

        Returns:
            error (AppError): The result of the configuration read
            operation.
    '''

    error = AppError.NO_ERROR

    self.configFilePath = configFilePath

    # Read the configuration
    try:
      config = open(configFilePath, 'r')
    except:
      error = AppError.CONFIG_FAILED
      print("Error: Failed to open configuration file.")
    else:
      try:
        # Loads the JSON configuration.
        jsonConfig = json.load(config)

        # Get the configuration items
        self.dbName          = jsonConfig["dbName"]
        self.slotStartTime   = int(jsonConfig["slotStartTime"])
        self.slotEndTime     = int(jsonConfig["slotEndTime"])
        self.walkinStartTime = int(jsonConfig["walkinStartTime"])
        self.walkinEndTime   = int(jsonConfig["walkinEndTime"])
        self.slotDuration    = int(jsonConfig["slotDuration"])
        self.dateTimestamp   = int(jsonConfig["date"])
        self.checkBadge      = jsonConfig["checkBadge"]
        self.edition         = jsonConfig["edition"]
        self.location        = jsonConfig["location"]
        self.adminLogin      = jsonConfig["adminLogin"]
        self.adminPass       = jsonConfig["adminPass"]
        self.mailServer      = jsonConfig["mailServer"]
        self.mailPort        = jsonConfig["mailPort"]
        self.mailUsername    = jsonConfig["mailUsername"]
        self.mailPassword    = jsonConfig["mailPassword"]

        dateFromStamp = datetime.datetime.fromtimestamp(self.dateTimestamp)
        self.dateDay = dateFromStamp.weekday()
        self.dateReadable = dateFromStamp.strftime("%B %d, %Y")

      except Exception as exc:
        error = AppError.CONFIG_FAILED

        print("Error: Failed to read configuration file. {}".format(exc))

    return error