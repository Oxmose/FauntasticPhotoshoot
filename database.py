################################################################################
# IMPORTS
################################################################################
from threading                   import Lock
from apperror                    import AppError
from sqlalchemy                  import select
from sqlalchemy                  import delete
from sqlalchemy                  import update
from flask_sqlalchemy            import SQLAlchemy
from random                      import randint
################################################################################
# CONSTANTS
################################################################################
# None

################################################################################
# GLOBAL VARIABLES
################################################################################
db = SQLAlchemy()

################################################################################
# FUNCTIONS
################################################################################
# None

################################################################################
# CLASSES
################################################################################
class PhotoshootSlot(db.Model):
  timeSlot = db.Column(db.String(5), unique = True, nullable = False, primary_key = True)
  email = db.Column(db.String(256), unique = False, nullable = False)
  badgeNumber = db.Column(db.Integer, unique = True, nullable = False)
  nickname = db.Column(db.String(256), unique = False, nullable = False)
  partySize = db.Column(db.String(256), unique = False, nullable = False)
  status = db.Column(db.Integer, unique = False, nullable = False)
  cancelCode = db.Column(db.Integer, unique = False, nullable = False)

class PhotoshootSlotItem():
  timeSlot = -1
  email = ""
  badgeNumber = -1
  nickname = ""
  partySize = -1
  status = -1
  cancelCode = -1

class DatabaseManager():
    def __init__(self, app):
      db.init_app(app)
      with app.app_context():
        db.create_all()
      self.lock = Lock()

    def Lock(self):
      self.lock.acquire()

    def Unlock(self):
      self.lock.release()

    def BadgeNumberExists(self, badgeNumber):
      query = select(PhotoshootSlot).where(PhotoshootSlot.badgeNumber == badgeNumber)
      found = db.session.execute(query).first() is not None
      return found

    def SlotAvailable(self, timeSlot):
      query = select(PhotoshootSlot).where(PhotoshootSlot.timeSlot == timeSlot)
      found = db.session.execute(query).first() is None
      return found

    def GetSlotsCount(self):
      found = db.session.query(PhotoshootSlot).count()
      return found

    def AddBooking(self, badgeNumber, nickname, email, participantsCount, timeSlot, agreement):
      # Generate the cancel code
      cancelCode = randint(100000, 999999)

      # Create booking
      slot = PhotoshootSlot(
        timeSlot = timeSlot,
        email = email,
        nickname = nickname,
        badgeNumber = badgeNumber,
        partySize = participantsCount,
        status = agreement,
        cancelCode = cancelCode
      )

      # Add booking
      try:
        db.session.add(slot)
        db.session.commit()
        error = AppError.NO_ERROR
      except:
        error = AppError.BOOKING_FAILED

      return error, cancelCode

    def GetBadgeNickname(self, badgeNumber):
      # TODO: Scrap badge nicknames
      return "UknownFur"

    def GetTimeSlotInfo(self, badgeNumber, email):
      error = AppError.NO_ERROR
      timeSlot = -1
      nickname = ""
      query = select(PhotoshootSlot).where(PhotoshootSlot.badgeNumber == badgeNumber)
      item = db.session.execute(query).first()
      if item is not None:
        data = item._mapping['PhotoshootSlot']
        if data.email == email:
          timeSlot = data.timeSlot
          nickname = data.nickname
        else:
          error = AppError.EMAIL_MISMATCH
      else:
        error = AppError.BADGE_NOT_FOUND

      return error, timeSlot, nickname

    def CheckCancelationCode(self, timeSlot, badgeNumber, cancelationCode):
      valid = False
      query = select(PhotoshootSlot).where(PhotoshootSlot.timeSlot == timeSlot)
      item = db.session.execute(query).first()
      if item is not None:
        data = item._mapping['PhotoshootSlot']
        if data.badgeNumber == badgeNumber and data.cancelCode == cancelationCode:
          valid = True

      return valid

    def RemoveBooking(self, timeSlot):
      query = delete(PhotoshootSlot).where(PhotoshootSlot.timeSlot == timeSlot)
      result = db.session.execute(query)
      if result.rowcount != 1:
        return AppError.INVALID_CANCELATION

      db.session.commit()
      return AppError.NO_ERROR

    def GetBookings(self):
      booking = []
      query = select(PhotoshootSlot)
      items = db.session.execute(query)
      if items is not None:
        for row in items:
          data = row._mapping['PhotoshootSlot']
          slotData = PhotoshootSlotItem()
          slotData.timeSlot = data.timeSlot
          slotData.email = data.email
          slotData.badgeNumber = data.badgeNumber
          slotData.nickname = data.nickname
          slotData.partySize = data.partySize
          slotData.status = data.status
          slotData.cancelCode = data.cancelCode

          booking.append(slotData)

      return booking

    def SetSlotStatus(self, timeSlot, status):
      query = update(PhotoshootSlot).where(PhotoshootSlot.timeSlot == timeSlot).values(status = status)
      db.session.execute(query)
      db.session.commit()
