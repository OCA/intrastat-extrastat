This module contains common functions for the intrastat reporting and
should be used in combination with the generic reporting module
*intrastat_product* and with the country-specific reporting modules such
as:

- *l10n_fr_intrastat_service*: the module for the *Déclaration
  Européenne des Services* (DES) for France
- *l10n_fr_intrastat_product*: the module for the *Déclaration d'Echange
  de Biens* (DEB) for France
- *l10n_be_intrastat_product*: the module for the Intrastat Declaration
  for Belgium.

Since Odoo 20.0, the offline VAT number validation is part of the *base*
module, so this module no longer depends on *base_vat*. The VIES
validation is now provided by the optional *l10n_eu_account_vies* module,
which is installed when *Verify VAT Numbers* is enabled in the
*Invoicing* settings.
