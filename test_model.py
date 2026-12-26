import unittest
from scipy.optimize import check_grad
from model import load, loss, fit, coefficients, validate, scenarios, np


class TestChoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x, cls.y, cls.groups = load()
        cls.b = fit(cls.x, cls.y)

    def test_gradient(self):
        def objective(b):
            return loss(b, self.x, self.y)
        err = check_grad(lambda b: objective(b)[0], lambda b: objective(b)[1],
                         np.array([-.2, .2, -1., .1, -.2]))
        self.assertLess(err, 1e-5)

    def test_logitr_reference(self):
        # https://jhelvy.github.io/logitr/articles/mnl_models.html
        np.testing.assert_allclose(self.b, [-.366584,.491434,-3.715600,-.641184,.734571], atol=5e-6)
        ll = -len(self.y)*loss(self.b,self.x,self.y)[0]
        self.assertAlmostEqual(ll,-2656.8878779,places=5)
        stats = coefficients(self.x,self.y,self.groups,self.b)
        self.assertTrue((stats.household_se > 0).all())

    def test_held_out(self):
        p, report = validate(self.x,self.y,self.groups)
        np.testing.assert_allclose(p.sum(axis=1),1)
        pooled = report[report.fold=='pooled']
        self.assertAlmostEqual(pooled.iloc[1].accuracy,.5)
        self.assertLess(pooled.iloc[1].log_loss,pooled.iloc[0].log_loss)

    def test_simulations(self):
        s = scenarios(self.x,self.b)
        np.testing.assert_allclose(s.iloc[:,-4:].sum(axis=1),1)
        np.testing.assert_allclose(s[s.price_change_pct==0].iloc[:,5:7],100)
        for _, group in s.groupby('changed_brand'):
            self.assertTrue((np.diff(group.new_share)<0).all())
        # Numerical derivative of brand share under a proportional price change.
        from scipy.special import softmax
        eps = 1e-5
        def share(multiplier):
            x = self.x.copy()
            x[:,0,0] *= multiplier
            return softmax(x@self.b,axis=1)[:,0].mean()
        derivative = (share(1+eps)-share(1-eps))/(2*eps*share(1))
        self.assertAlmostEqual(derivative,s.elasticity.iloc[0],places=6)
