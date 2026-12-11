
## 2026-11-08 Convert Exempt columns (script scripts/clean_exempt.py)
- loan_to_value_ratio: new column loan_to_value_ratio_num holds the number; Exempt (6,469) and blank (62,569) set to missing; 69,038 rows missing, 110,155 rows numeric, no rows removed
- interest_rate: new column interest_rate_num holds the number; Exempt (6,470) and blank (49,540) set to missing; 56,010 rows missing, 123,183 rows numeric, no rows removed
- rate_spread: new column rate_spread_num holds the number; Exempt (6,470) and blank (78,915) set to missing; 85,385 rows missing, 93,808 rows numeric, no rows removed
- total_loan_costs: new column total_loan_costs_num holds the number; Exempt (6,470) and blank (71,272) set to missing; 77,742 rows missing, 101,451 rows numeric, no rows removed
- total_points_and_fees: new column total_points_and_fees_num holds the number; Exempt (6,470) and blank (172,420) set to missing; 178,890 rows missing, 303 rows numeric, no rows removed
- origination_charges: new column origination_charges_num holds the number; Exempt (6,470) and blank (70,967) set to missing; 77,437 rows missing, 101,756 rows numeric, no rows removed
- discount_points: new column discount_points_num holds the number; Exempt (6,470) and blank (129,710) set to missing; 136,180 rows missing, 43,013 rows numeric, no rows removed
- lender_credits: new column lender_credits_num holds the number; Exempt (6,470) and blank (136,641) set to missing; 143,111 rows missing, 36,082 rows numeric, no rows removed
- loan_term: new column loan_term_num holds the number; Exempt (6,470) and blank (1,202) set to missing; 7,672 rows missing, 171,521 rows numeric, no rows removed
- prepayment_penalty_term: new column prepayment_penalty_term_num holds the number; Exempt (6,472) and blank (170,291) set to missing; 176,763 rows missing, 2,430 rows numeric, no rows removed
- intro_rate_period: new column intro_rate_period_num holds the number; Exempt (6,469) and blank (149,686) set to missing; 156,155 rows missing, 23,038 rows numeric, no rows removed
- property_value: new column property_value_num holds the number; Exempt (6,470) and blank (38,863) set to missing; 45,333 rows missing, 133,860 rows numeric, no rows removed
- multifamily_affordable_units: new column multifamily_affordable_units_num holds the number; Exempt (6,467) and blank (172,365) set to missing; 178,832 rows missing, 361 rows numeric, no rows removed
- check: rows 179,193 before and after; columns 99 to 112; loan_amount total 46,174,395,000.0 before and 46,174,395,000.0 after

## 2026-11-08 DTI bracket (script scripts/clean_dti_bucket.py)
- debt_to_income_ratio: new column dti_bucket; published brackets kept, 43,346 whole numbers (36 to 49) set to 36%-49%; Exempt (6,467) and blank (62,593) set to missing; 69,060 rows missing, no rows removed
- check: rows 179,193 before and after; columns 112 to 113; loan_amount total 46,174,395,000.0 before and 46,174,395,000.0 after

## 2026-11-08 Add label columns (script scripts/add_labels.py)
- loan_type: new column loan_type_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- loan_purpose: new column loan_purpose_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- action_taken: new column action_taken_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- lien_status: new column lien_status_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- occupancy_type: new column occupancy_type_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- purchaser_type: new column purchaser_type_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- denial_reason-1: new column denial_reason-1_label placed next to it; 179,193 rows labeled, 0 rows with no label (codes: none), no rows removed
- check: rows 179,193 before and after; columns 113 to 120; loan_amount total 46,174,395,000.0 before and 46,174,395,000.0 after

## 2026-11-09 Add lender name (script scripts/add_lender.py)
- lei: new column lender placed next to it, holding the name from each lender's latest year in the filers file; 179,193 rows named, 0 rows with no name, no rows removed; 90 lenders have more than one exact name
- check: rows 179,193 before and after; columns 120 to 121; loan_amount total 46,174,395,000.0 before and 46,174,395,000.0 after

## 2026-12-08 Build base county table (script scripts/build_county_base.py)
- join population by GEO_ID: 3,222 of 3,222 counties matched
- join rent by GEO_ID: 3,222 of 3,222 counties matched
- join earnings by GEO_ID: 3,222 of 3,222 counties matched
- check after build: rows 3,222; columns 10; population total 335,642,425
- rent_raw: converted to number in new column rent_usd; codes set to missing, 10 rows affected (-666666666 (estimate could not be computed (too few sample cases)): 10); 0 rows had no value in the source file; 3,212 rows have a value
- check after step 1 rent: rows 3,222; columns 11; population total 335,642,425
- earn_bach_raw: converted to number in new column earn_bach_usd; codes set to missing, 21 rows affected (-666666666 (estimate could not be computed (too few sample cases)): 21); 0 rows had no value in the source file; 3,201 rows have a value
- check after step 2 earnings: rows 3,222; columns 12; population total 335,642,425

## 2026-12-08 Filter: remove Puerto Rico (script scripts/filter_drop_pr.py)
- filter state_fips == 72: 78 rows removed (population 3,254,885); rows 3,222 before, 3,144 after
- check: columns 12 before and 12 after; population total 335,642,425 before, 332,387,540 after; 51 state codes remain

## 2026-12-08 Join CHR 2025 homicide rate (script scripts/join_chr_homicide.py)
- check after load: rows 3,144; columns 12; population total 332,387,540
- join CHR by fips: 3,144 of 3,144 counties found in the CHR file; 0 not found (none); 8 CHR counties not in our table (09001, 09003, 09005, 09007, 09009, 09011, 09013, 09015)
- check after step 1 join: rows 3,144; columns 15; population total 332,387,540
- homicide_raw: converted to decimal in new column homicide_per_100k; blank (suppressed) values stay missing; 1,425 rows have a value, 1,719 rows are missing; no codes found
- check after step 2 homicide: rows 3,144; columns 16; population total 332,387,540

## 2026-12-08 Join CBP 2023 NAICS 71 establishments (script scripts/join_cbp_culture.py)
- check after load: rows 3,144; columns 16; population total 332,387,540
- join CBP NAICS 71 by fips: 2,496 of 3,144 counties found; 648 not in CBP; 0 CBP codes not in our table (none)
- check after step 1 join: rows 3,144; columns 17; population total 332,387,540
- arts_est_raw: converted to whole number in new column arts_est; counties absent from CBP set to 0 (no NAICS 71 establishments), 648 rows affected
- check after step 2 arts_est: rows 3,144; columns 18; population total 332,387,540
- culture_per_10k: new column, arts_est / population x 10,000; 3,144 rows have a value
- check after step 3 culture_per_10k: rows 3,144; columns 19; population total 332,387,540

## 2026-12-08 Filter: population at least 20,000 (script scripts/filter_min_population.py)
- filter population >= 20,000: 1,331 rows removed; rows 3,144 before, 1,813 after
- check: columns 19 before and 19 after; population total 332,387,540 before, 319,581,452 after; counties with a value: rent_usd 1,813, earn_bach_usd 1,813, homicide_per_100k 1,282, culture_per_10k 1,813; all four: 1,282
