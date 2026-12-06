#!/usr/bin/env python3

# File: code/applicants.py

"""
code/applicants.py and
code/people.py support logic.py.
code/people.py supports code/applicants.py.
"""

try: import cli as ui
except ImportError: from code import cli as ui
try: import helpers
except ImportError: from code import helpers
try: import data
except ImportError: from code import data
try: import people
except ImportError: from code import people
try: import letters
except ImportError: from code import letters

app_letters = "app_letters.txt"  ## *
  ## * not yet used 

ap_fee = 25
key_status_mapping = { # entry to update:
#       "new_member":  11,  # special situation
# after fees are paid & acknowledged we want to set
# begin and end for status 11 and begin a year later
# for status 15.
        "notified":     9,  # acknowledged
        "dues_paid":    8,  # dues_paid, acknowledge
        "approved":     7,  # needs notified
        "meeting3":     6,  # attended 3 meeting
        "meeting2":     5,  # attended 2 meeting
        "meeting1":     4,  # attended 1 meeting
#       "no_meetings":  3,  # no meetngs yet
        "fee_rcvd":     2,  # needs acknowledged
        "app_rcvd":     1,

        }
for_reference = ''' Stati:
1|a-|Application received without fee
2|a|Application complete but not yet acknowledged
3|a0|No meetings yet
4|a1|Attended one meeting
5|a2|Attended two meetings
6|a3|Attended three (or more) meetings
7|ai|Inducted, needs to be notified
8|ad|Inducted & notified, membership pending payment of dues
9|av|Vacancy ready to be filled pending payment of dues
10|aw|Inducted & notified, awaiting vacancy
11|am|New Member
12|be|Email on record being rejected
13|ba|Postal address => mail returned
14|h|Honorary Member
15|m|Current Member
16|i|Inactive (continuing to receive minutes)
17|r|Retiring/Giving up Club Membership
18|t|Membership terminated (probably non payment of fees)
19|w|Fees being waived
20|z1_pres|President
21|z2_vp|VicePresident
22|z3_sec|Secretary
23|z4_treasurer|Treasurer
24|z5_d_odd|Director-odd yr
25|z6_d_even|Director-even yr
26|zae|Application expired or withdrawn
27|zzz|No longer a member
28|zzd|Deceased
29|mc|Membership Chair
30|com|Committee member
'''

def get_sponsors():  
    """
    Prompts for two People table records and
    returns a mapping including both with
    keys prefaced by "s1_" and "s2_"
    """
    while True:
        sponsors = []
        while len(sponsors)<2:
            data.announce(header="Need 2 sponsors..",
              text=f"Enter sponsor #{len(sponsors)+1}:")
            sponsor = people.get_person()
            if sponsor:
                pass
                sponsors.append(sponsor)
        for key, val in sponsors[0].items():
            ret0 = {f"s1_{key}": val for
                    key, val in sponsors[0].items()}
        for key, val in sponsors[1].items():
            k = f"s2_{key}"
            ret1 = {f"s2_{key}": val for
                    key, val in sponsors[1].items()}
        ret = ret0 | ret1
        res = dict(sorted(ret.items()))
        # emails provided by keys "s1_email" & "s2_email"
        return res

def add_sponsors(applicant):
    """
    Adds sponsor data and 
    Empty fields for first 3 date keys
    to a new person (applicant param) mapping.
    Returns the updated "applicant" parameter.
    Does _not_ change the data base!
    The applicant mapping does NOT include meeting2, ....
    """
    yn = input(
        "Enter sponsor data (yY) or collect from file?: ")
    if not (yn and yn[0] in ("yY")): 
        return helpers.load_json_file(
                "B_sponsors_incl.json")
    sponsors = get_sponsors()  # user input
    for key in sponsors.keys():
        applicant[key] = sponsors[key]
    applicant["app_rcvd"] = ""
    applicant["fee_rcvd"] = ""
    applicant["meeting1"] = ""
    helpers.dump2json(applicant, "B_sponsors_incl.json")
    return applicant

def add_date_keys(applicant):
    """
    Updates the mapping.
    Does _not_ change the data base!
    Add 0-?? of the Applicant table date entries.
    and on basis of them adds "statusID" to mapping.

    """
    ap_mapping = ui.add_info(applicant,
                "app_rcvd", "fee_rcvd", "meeting1",
                "meeting2", "meeting3", "approved",
                "dues_paid", "notified",
                header="Applicant Dates",
                text="Add dates as appropriate:")
    if not (isinstance(applicant, dict) 
            and isinstance(ap_mapping, dict)):
        print("major problem in code/logic.add_dates")
        return
    # debugging...
    for k,v in ap_mapping.items():
        print(f"{k}: {v}")
        _ = input()
    for key in ("notified", "dues_paid", "approved", 
                "meeting3", "meeting2","meeting1",
                "fee_rcvd", "app_rcvd"):
        if ap_mapping[key]:
            ap_mapping["statusID"] = key_status_mapping[key]
            ap_mapping["begin"] = ap_mapping[key]
#           if key == "fee_rcvd":
#               ap_mapping[] = 
            break
    if ap_mapping["fee_rcvd"]:
        ap_mapping["fee"] = ap_fee
    return applicant | ap_mapping

def add_letter(mapping):
    f"""
    Generate or add to text file <app_letters>.
    Mapping must contain data needed.
    Acknowledgements that application +/- fee
    have been received.
    """
    print(add_letter.__doc__)
    letters.append_letter(mapping)

def create_applicant_mapping():
    """
    Creates a Person table entry and...
    returns an applicant mapping which includes
    sponsors, applicable dates and receipts data
    as applicable but...
    DOES NOT make any other table entries.
    """
    mapping = people.create_person()
    if not mapping: return
    mapping = add_sponsors(mapping)
    if not mapping: return
    mapping = add_date_keys(mapping)
    if not mapping: return
    return mapping

def store_applicant(mapping):
    """
    <mapping> (comes from a call to people.create_person)
    and is used to create appropriate entries into
    the Applicant, Person_Status, +/- Receipts tables
    key/value pairs assigned to <mapping>.
    """
#   Check if using appropriate prefixes i.e. P, not A
    data.create_applicant_entry(mapping)
    data.create_person_status_entry(mapping)
    data.create_app_receipts_entry(mapping)
    add_letter(mapping)

## enter_applicnat does the same???
def enter_applicant():     # called by main.py
    """
    Creates a Person entry, and to its mapping
    adds necessary Applicant data before calling 
    <store_applicant(mapping)> which populates
    the Applicant, Person_Status and Receipts tables
    and also creates a letter if appropriate.
    """
    mapping = people.create_person()
    mapping = add_sponsors(mapping)
    mapping = add_dates(mapping)    # ERROR
    store_applicant(mapping)

def pick_applicant(id_=None):
    """
    Returns a mapping (/w personID) of chosen applicant
    or None
    """
    if id_: return data.get_applicant(id_)
    else: id_ = 0
    ap_map = {
              "first": "",
              "last": "",
              "suffix": "",
              }
    appl = data.entries(ap_map,
        header="Pick Applicant",
        text="Provide name clues.")
    rec = people.get_person()
    id_ = rec["personID"]
    if not id_: return
    return data.get_applicant(id_)

def update_applicant():
    """
    ### INCOMPLETE   Doesn't do letters. ###  
    Provides for addition of dates to Applicant table
    and Status table updates
    If not <id_>, calls people.get_person to get an ID
    Returns None if fails to find an applicant.
    """
    # first must pick an applicant...
    while True:
        id_ = ui.enter_text("Enter personID",
                         "'0' if unknown '-1' to abort.")
        try:
            id_ = int(id_)
        except ValueError:
            continue
        break
    if id_ < 0:
        print("Aborted entering a personID in...")
        loc = "update_applicant in code/applicants.py"
        print(f"{loc}")
        return
    # get that applicants data ( > mapping)
    mapping = pick_applicant(id_)
    # store data (just during development..
    helpers.dump2json(mapping,    # dump
            "applicant2update.json")
    # get the first vacant key ==> key2fill
    # used to specify applicants status...
    # Problem because looking for kes that don't exist!
    # hence need to add meeting2... keys /w blank values
    ret = {}
    keys = list(mapping.keys())
    date_keys = keys[-8:]
    date_slot = None
    for date_key in date_keys:  # finds first empty date slot
        if not mapping[date_key]:  # found key2fill
            key2update = date_key  # ..first empty key
            break  # key2update is 1st empty date_key
    # user input: date the status change took place...
    # set up user interface:
    header=f"{mapping['P_first']} {mapping['P_last']}"
    if mapping["P_suffix"]:
        header = header + mapping["P_suffix"]
    text="Enter date (yyyymmdd)"
    # get key (of new data/date) to present to user...
    d = {"new_date": "", }
    # get the date: user entry...
    ret = data.entries(d, header=header, text=text)
#   _ = input(ret)
    mapping["date"] = ret["new_date"]
    # store data /w dates ...
    helpers.dump2json(mapping,    # dump
            "applicant_w_new_date.json")
    # 1st update Applicant table with new date...
######   def add_date(personID, date_key, date):
    date_key = date_key.split("_")[1]
    data.add_date(mapping["P_personID"],
                date_key, mapping["date"])
    # now need 1 update & 1 insertion re Person_Status table
    # next 2 vars must match Sql/ asuc_f and asuo_fff
    mapping["status2open"] =  key_status_mapping[
                                      date_key]
    mapping["status2close"] = key_status_mapping[
                                      date_key] - 1
    # update old & create new entry: Person_Status table:
    helpers.dump2json(mapping,
            "applicant_w_stati2change.json")
    mapping["personID"] = mapping["P_personID"]
    data.update_applicant_status(mapping)
    # ^ updates and inserts new entry in Applicant table
    # need to add sponsor data!!
    mapping = add_sponsors(mapping)
    # pass info to letters to create emails
    # not yet implemented properly
#   letters.generate_letter(_letter_, mapping)



def ck_get_sponsors():
    for key, val in get_sponsors().items():
        print(f"{key}: {val}")

def ck_new_applicant():
    print("Running get_applicant.py")
    dest = "ck_app_entry.json"
    mapping = new_applicant()

    if mapping:
        with open(dest, 'w') as outf:
            json.dump(mapping, outf, indent=2)
        print("(Applicant) data dumped to "
                + f"{outf.name}")
        yn = input(
            "Print to screen as well? (yn): ")
        if yn and yn[0] in "yY":
            for key, val in mapping.items():
                print(f"{key}: {val}")
    else:
        print(f"new_applicant returned {mapping}")

def ck_add_sponsors():
    app_mapping = {"P_personID": 250,
                   }
    res = add_sponsors(app_mapping)
    for key, val in res.items():
        print(f"{key}: {val}")
    pass

def main():
    """
    A scaled down version of ../main.py
    """
    cmds_available = [
        get_sponsors,
        enter_applicant,
        update_applicant,
        ] 
    cmd = data.choose(cmds_available)  # may want to
        #  add default key word params header & text
    print()
    print(f"About to run {cmd.__name__} ...")
    res = cmd()
    print(f"Finished running {cmd.__name__} ==> ", end='')
    print(res)

if __name__ == "__main__":
    print("Running code/applicants.py")
    main()
#   ck_add_sponsors()
error = """
  File "/home/alex/Git/RBC/./main.py", line 73, in <module>
    main()
  File "/home/alex/Git/RBC/./main.py", line 61, in main
    res = command()
          ^^^^^^^^^
  File "/home/alex/Git/RBC/code/applicants.py", line 210, in enter_applicant
    mapping = add_dates(mapping)
              ^^^^^^^^^
NameError: name 'add_dates' is not defined. Did you mean: 'add_date_keys'?
"""
