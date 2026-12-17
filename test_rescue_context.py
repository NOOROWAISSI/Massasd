"""Offline regression tests for Arabic chat/voice rescue context."""
import unittest
from live_voice_v51 import _rescue_ar, is_rescue_request

def reply(*turns):
    return _rescue_ar([{'role':'user','content':t} for t in turns])

class RescueContextTests(unittest.TestCase):
    def test_voice_rice_alias(self):
        answer=reply('وكان المي كثير شو اعمل','الروز خرب معي')
        self.assertIsNotNone(answer)
        self.assertIn('رز',answer)
        self.assertNotIn('مقلوبة',answer)
    def test_near_finished_maqluba(self):
        answer=reply('الطبخة طلعت مالحة شو أعمل؟','بس مقلوبة والمي فيها كثيرة وشبه جاهزة.')
        self.assertIn('مقلوبة',answer)
        self.assertIn('افتح الغطا',answer)
    def test_sour_grape_leaves(self):
        answer=reply('الرز خرب معي وكانت المي كتير','طيب قاعد بعمل دوالي او ورق عنب وطلع حامض كثيير')
        self.assertIn('وقف إضافة الليمون',answer)
        self.assertIn('الدوالي',answer)
    def test_sweet_yogurt(self):
        self.assertIn('لبن سادة غير محلّى',reply('طيب بعمل شوربة لبن وطلعت حلوة'))
    def test_salty_yogurt_followup(self):
        answer=reply('طيب بعمل شوربة لبن وطلعت حلوة','حطيت ملح وطلع كثيير فصارت مالحة')
        self.assertIn('لبن سادة غير مملح',answer)
    def test_maggi_kabsa(self):
        answer=reply('الرز خرب معي وكانت المي كتير شو اعمل','طيب بعمل في كبسة وحسيت اني حكيت ماجي كثيير')
        self.assertIn('الماجي والملح',answer)
        self.assertIn('كبسة',answer)
        self.assertNotIn('السائل الحر',answer)
    def test_maggi_definition(self):
        self.assertIn('مكعبات المرق',reply('بتعرف شو الماجي؟'))
    def test_chili_followup(self):
        self.assertIn('الشطة',reply('الطبخة طلعت مالحة شو أعمل','بس مقلوبة','البهار حار كثير'))
    def test_new_dish_does_not_inherit_stage(self):
        answer=reply('المقلوبة استوت والمي كثيرة','طيب بعمل كبسة وحطيت ماجي كثير')
        self.assertIn('بأي مرحلة',answer)
    def test_recipe_not_intercepted(self):
        self.assertIsNone(reply('كيف اعمل مقلوبة؟'))
        self.assertFalse(is_rescue_request('كيف اعمل مقلوبة؟'))
    def test_unhandled_rescue_routed(self):
        self.assertTrue(is_rescue_request('الطبخة احترقت شو اعمل'))
    def test_transcript_not_state(self):
        self.assertIn('محادثة كاملة',reply('MASSAD Chef أنت رز MASSAD Chef أنت كبسة'))

    def test_salty_maqluba_on_stove(self):
        answer=reply('عملت مقلوبة وهيها على النار وطلعت مالحة شو اعمل')
        self.assertIn('بما إن مقلوبة لسه على النار',answer)
        self.assertIn('بنفس الكمية',answer)
        self.assertNotIn('لبن',answer)
        self.assertNotIn('رايب',answer)
    def test_stage_correction_on_stove(self):
        answer=reply('عملت مقلوبة وهيها على النار وطلعت مالحة شو اعمل','قلتلك على النار')
        self.assertIn('لسه في مرق ظاهر',answer)
        self.assertNotIn('لبن',answer)
    def test_finished_salty_rice(self):
        answer=reply('المقلوبة استوت وطلعت مالحة')
        self.assertIn('رز مطبوخ بدون ملح',answer)
        self.assertNotIn('بدله بنفس الكمية',answer)
    def test_salty_rice_unknown_stage(self):
        self.assertIn('هل الرز لسه على النار',reply('المقلوبة مالحة شو اعمل'))

    def test_grape_leaves_reverse_water_wording(self):
        answer=reply('عملت مقلوبة وهيها على النار وطلعت مالحة شو اعمل','بعنل دوالي وحطيت كثير مي شو اعمل')
        self.assertIn('بالدوالي',answer)
        self.assertIn('مغرفة',answer)
        self.assertNotIn('مقلوبة',answer)
    def test_explicit_dish_correction(self):
        answer=reply('المقلوبة فيها مي كثير','بقلك دوالي')
        self.assertIn('بالدوالي',answer)
        self.assertNotIn('مقلوبة',answer)
    def test_grape_leaves_repeat_correction(self):
        answer=reply('عملت مقلوبة وهيها على النار وطلعت مالحة شو اعمل','بعنل دوالي وحطيت كثير مي شو اعمل','بقلك دوالي')
        self.assertIn('بالدوالي',answer)
        self.assertNotIn('مقلوبة',answer)

if __name__=='__main__':
    unittest.main()
