import setuptools

with open('VERSION.txt', 'r') as f:
    version = f.read().strip()

setuptools.setup(
    name="odoo14-addons-open-synergy-ssi-school-hr-manpower",
    description="Meta package for open-synergy-ssi-school-hr-manpower Odoo addons",
    version=version,
    install_requires=[
        'odoo14-addon-ssi_hr_manpower_planning_school',
        'odoo14-addon-ssi_hr_manpower_planning_school_duty_roster',
        'odoo14-addon-ssi_hr_manpower_planning_school_extracurricular',
        'odoo14-addon-ssi_hr_manpower_planning_school_recruitment',
        'odoo14-addon-ssi_hr_manpower_planning_school_sub_subject',
        'odoo14-addon-ssi_hr_manpower_planning_school_talent_development',
    ],
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Odoo',
        'Framework :: Odoo :: 14.0',
    ]
)
