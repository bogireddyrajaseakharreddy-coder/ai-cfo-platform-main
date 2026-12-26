OWNER = "OWNER"
ADMIN = "ADMIN"
ACCOUNTANT = "ACCOUNTANT"
VIEWER = "VIEWER"

# A viewer can read everything in the organisation but change nothing.
CAN_WRITE = {OWNER, ADMIN, ACCOUNTANT}
