# Spatial Equity: What Patterns Characterized How Lower Manhattan Blocks Were Prioritized for Testing?

## 1. Project Overview

This project examines the spatial distribution of environmental testing-related archival records across Lower Manhattan following the September 11 attacks.

The analysis focuses on four main questions:

- How were testing-related records distributed across buildings and Tax Blocks?
- Did testing patterns differ across building types?
- Were building characteristics associated with testing presence?
- Did some buildings get testing records earlier than others?

## 2. Data and Analysis

The dataset was filtered to include 846 unique buildings across 125 Lower Manhattan Tax Blocks. The data used include buildings.parquet and building_mentions.parquet.

The analysis was organized into four parts:

### 2.1 Spatial Distribution of Testing-Related Records

- Matched building identifiers (BINs) with Tax Block information using BBLs and NYC Building Footprints data.
- Defined building-level testing presence as having at least one associated testing-related page.
- Calculated testing coverage across buildings and Tax Blocks.
- Used heatmaps to visualize the spatial distribution of testing-related page associations and building-level testing coverage.

### 2.2 Building Type Analysis

- Classified buildings into residential, office, retail/commercial, hospitality, mixed-use, and other categories.
- Used Chi-square tests to examine differences in testing presence across building types.
- Applied Kruskal–Wallis tests and post-hoc pairwise comparisons to examine differences in testing-page counts among buildings with testing records.

### 2.3 Building Characteristics Analysis

- Compared tested and untested buildings based on building area, number of floors, year built, and unit counts.
- Conducted Mann–Whitney U tests and Welch's t-tests.
- Examined correlations between building characteristics and testing-page counts using Spearman correlation.
- Used multiple logistic regression to examine the relationship between building characteristics and testing presence.

### 2.4 Timing of Testing Records

- Used the 846 buildings with a building number (BIN), leaving out lot-level (BBL) rows so the same place is not counted twice.
- Defined each building's first testing record as the earliest lab or sampling report tagged to it after 9/11.
- Used the document date as a proxy for the testing date. For lab reports that state a sample date, the two are within 30 days in 91% of cases.
- Compared how quickly commercial, residential, large and small buildings got a testing record, using cumulative curves and log-rank tests, also within groups of buildings named on a similar number of pages.

## 3. Key Findings

### 3.1 Spatial Distribution

- From the building level: Testing-related archival records were unevenly distributed across the Lower Manhattan building samples, which present a right-skewed form.
![distribution of test counts of buildings](../outputs/figures/spatial/distribution%20of%20test%20counts%20of%20buildings.png)

- From the tax block level : The distribution of testing-related pages varied substantially across Tax Blocks. However, a higher volume of associated pages did not necessarily correspond to a higher building-level testing coverage rate. For example, Tax Block 1-00151 had 278 associated testing-related pages, while only 12.5% of its sampled buildings had testing records. In contrast, Tax Block 1-00126 had a 100% sample testing coverage rate despite having only two sampled buildings.

![heatmap of testing counts by tax block](../outputs/figures/spatial/%20heatmap%20of%20testing%20counts%20by%20tax%20block.png)


![heatmap of testing coverage by tax block](../outputs/figures/spatial/%20heatmap%20of%20testing%20coverage%20by%20tax%20block.png)

![test-related records of tax blocks](../outputs/figures/spatial/test-related%20records%20of%20tax%20blocks.png)


- Conclusion: These patterns suggest that page volume and building-level testing presence capture different aspects of the spatial distribution of archival records.

### 3.2 Building Type

- Testing presence did not differ significantly across building types (Chi-square test, p = 0.831).

![test-related records of different types of buildings](../outputs/figures/spatial/test-related%20records%20of%20different%20types%20of%20buildings.png)


![testing coverage of different types of buildings](../outputs/figures/spatial/testing%20coverage%20of%20different%20types%20of%20buildings.png)

- Testing-page counts among buildings with testing records showed significant overall differences across building types (Kruskal–Wallis test, p = 0.008).
 
- Hospitality buildings had the highest mean number of associated testing pages, while mixed-use buildings had the lowest.
- However, no individual pairwise differences remained statistically significant after Dunn's post-hoc pairwise comparisons.
![Dunn's post-hoc pairwise comparisons](../outputs/figures/spatial/Dunn's%20post-hoc%20pairwise%20comparisons.png)
- Conclusion: Building type was not significantly associated with the presence of testing-related records, although the overall distribution of testing-page counts differed across building types.

### 3.3 Building Characteristics

- Mann–Whitney U tests identified significant differences between tested and untested buildings in building area, number of floors, year built, and total units.

![Mann-Whitney U test](../outputs/figures/spatial/Mann-Whitey%20U%20test.png)
- Welch's t-tests confirmed significant differences in mean building area and year built.

![Welch's t-test results](../outputs/figures/spatial/Welch's%20t-test%20results.png)


- Spearman correlation analysis showed weak but statistically significant positive associations between the five examined building characteristics and testing-page counts.

![correlation of building characteristics](../outputs/figures/spatial/correlation%20of%20building%20characteristics.png)
 
- On account of the high correlation of different indexes, we only chose the building area(size),year built(age) and floors(height) as the indexes.
- In the multiple logistic regression model, building area remained significantly associated with testing presence after controlling for floors and year built (p = 0.006). Floors and year built were not statistically significant in the adjusted model.
![logit regression result](../outputs/figures/spatial/logit%20regression%20result.png)

### 3.4 Timing of Testing Records

- 166 of the 846 buildings had a dated lab or sampling report by the end of 2003 (notebook: [`notebooks/03.4_testing_timing.ipynb`](../notebooks/03.4_testing_timing.ipynb)).
![testing timing](../outputs/figures/spatial/testing_timing.png)

- By building type: A larger percentage of commercial buildings had a record by the end (22% vs 15%), but residential buildings got their first records earlier (median February 2002 vs June 2002). Among buildings named on a similar number of pages, there was no difference (log-rank test, p = 0.84).
- By building size: Large buildings got records earlier and more often (28% vs 16%, log-rank test, p < 0.001). Among buildings named on many pages, all sizes ended at about the same percentage (49–56%), although large buildings got theirs sooner (19.5% by December 2001, against 0% of small ones). Over the whole period, the size difference within these groups is not significant (log-rank test, p = 0.28).
- Conclusion: The hypothesis that commercial buildings were tested earlier is not supported. Testing records closely follow how often a building appears in the archive. The dates show when testing appears in the archive, not who decided the order, since much of the 2002 testing came from the EPA apartment cleanup program, which residents requested.

## 4. Overall Conclusion

The analysis found that testing-related archival records were unevenly distributed across Lower Manhattan buildings and Tax Blocks.

Building type was not significantly associated with testing presence, while building area showed the most consistent association across the building-level analyses. This association largely reflects how often a building appears in the archive (section 3.4).

The findings also highlight the importance of distinguishing between testing-page volume and building-level testing presence, as these measures capture different aspects of the archival record distribution.

The logistic regression model had limited explanatory power, suggesting that other factors may also be relevant to understanding the observed patterns.
