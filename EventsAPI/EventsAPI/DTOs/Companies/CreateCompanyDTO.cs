using System.ComponentModel.DataAnnotations;

namespace EventsAPI.DTOs.Companies
{
    public class CreateCompanyDto
    {
        [Required]
        [MaxLength(255)]
        public string Name { get; set; }
    }
}