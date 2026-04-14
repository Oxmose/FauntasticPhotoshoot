################################################################################
# IMPORTS
################################################################################
from enum import IntEnum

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
class AppError(IntEnum):
  """
  Application errors.
  This class provides the custom error used by the application.

  Constants
  ----------
  NO_ERROR
  CONFIG_FAILED

  Attributes
  ----------
  None

  Methods
  -------
  None
  """

  """ No error occured. """
  NO_ERROR = 0

  """ An error occured while loading the configuration. """
  CONFIG_FAILED = 1

  """ The badge is already present in the database. """
  BADGE_ALREADY_EXISTS = 2

  """ The slot is not available. """
  SLOT_NOT_AVAILABLE = 3

  """ Internal error while booking a slot. """
  BOOKING_FAILED = 4

  """ Badge number was not found in database. """
  BADGE_NOT_FOUND = 5

  """ Email does not correspond to badge number. """
  EMAIL_MISMATCH = 6

  """ Cancelation code or procedure is invalid. """
  INVALID_CANCELATION = 7